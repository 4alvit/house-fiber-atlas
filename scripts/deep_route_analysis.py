"""Independent routing/placement sensitivity study; never rewrites the design.

Only deep-route-* outputs are written.  The distance engine is independent of
calculate_dual: a fixed corner graph is solved by Floyd-Warshall, followed by
visibility links from each candidate and endpoint.  Assignment uses exact
two-bin cost differences and is independently checked by dynamic programming.
"""
from pathlib import Path
import csv
import hashlib
import heapq
import itertools
import json
import math
import re
import numpy as np
from shapely.geometry import LineString, Point, Polygon

ROOT = Path(__file__).resolve().parents[1]
EPS = 1e-9


def read(name):
    return json.loads((ROOT / name).read_text())


def path_length(path):
    return sum(math.dist(a, b) for a, b in zip(path, path[1:]))


def csv_out(name, rows):
    fields = list(dict.fromkeys(k for row in rows for k in row))
    with (ROOT / 'exports' / ('deep-route-' + name + '.csv')).open('w', newline='') as f:
        w = csv.DictWriter(f, fields, lineterminator='\n')
        w.writeheader()
        for row in rows:
            w.writerow({k: json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v for k, v in row.items()})


class IndependentDistances:
    def __init__(self, architecture, design):
        self.d = design
        self.vertices = np.array(architecture['attic_footprint'])
        self.poly = Polygon(self.vertices).buffer(1e-8)
        n = len(self.vertices)
        self.corner = np.full((n, n), np.inf)
        for i, a in enumerate(self.vertices):
            for j, b in enumerate(self.vertices):
                if self.visible(a, b):
                    self.corner[i, j] = math.dist(a, b)
        for k in range(n):
            self.corner = np.minimum(self.corner, self.corner[:, k, None] + self.corner[None, k, :])
        self.roof = design['garage']['roof_route']
        self.ends = design['endpoints']
        self.anchors = np.array([self.roof['roof_entry_xz'] if e['floor'] == 'garage' else e['anchor'] for e in self.ends])
        self.links = self.link_to_corners(self.anchors)
        self.fixed = self.endpoint_fixed()

    def visible(self, a, b):
        return math.dist(a, b) < EPS or self.poly.covers(LineString([a, b]))

    def link_to_corners(self, points):
        return np.array([[math.dist(a, b) if self.visible(a, b) else np.inf for b in self.vertices] for a in points])

    def distances(self, points, anchors=None):
        if anchors is None:
            anchors, links = self.anchors, self.links
        else:
            anchors = np.array(anchors)
            links = self.link_to_corners(anchors)
        start = self.link_to_corners(points)
        corner_to_end = np.min(self.corner[:, :, None] + links.T[None, :, :], axis=1)
        indirect = np.min(start[:, :, None] + corner_to_end[None, :, :], axis=1)
        for i, a in enumerate(points):
            for j, b in enumerate(anchors):
                if self.visible(a, b):
                    indirect[i, j] = min(indirect[i, j], math.dist(a, b))
        assert np.isfinite(indirect).all()
        return indirect

    def endpoint_fixed(self):
        d, roof = self.d, self.roof
        ay = d['parameters']['attic_cable_y_m']
        gy = d['garage']['elevations']['garage_ceiling_service_y_upper_m']
        lane = d['garage']['garage_perimeter_ceiling_lane_xz_m']
        ring = LineString(lane + [lane[0]])
        origin = ring.project(Point(roof['garage_exit_lane_xz']))
        values = []
        for e, anchor in zip(self.ends, self.anchors):
            if e['floor'] == 'garage':
                dest = ring.project(Point(e['garage_lane_entry_xz']))
                span = abs(dest - origin)
                perimeter = min(span, ring.length - span)
                wall = math.dist(roof['garage_exit_xyz'], [roof['garage_exit_lane_xz'][0], gy, roof['garage_exit_lane_xz'][1]])
                tail = math.dist(e['garage_lane_entry_xz'], [e['x'], e['z']])
                outside = path_length(roof['outdoor_route_xyz'])
                entry = math.dist(roof['roof_entry_xyz'], roof['attic_entry_xyz'])
                values.append(entry + outside + wall + perimeter + tail + gy - e['y'])
            else:
                values.append(ay - e['y'] + math.dist(anchor, [e['x'], e['z']]))
        return np.array(values)

    def geometric(self, sites, height=1.4):
        return self.distances([[c['x'], c['z']] for c in sites]) + 3 - height + self.fixed

    def actual_path(self, start, end):
        nodes = [list(start), list(end)] + self.vertices.tolist()
        costs, previous, queue = {0: 0.}, {}, [(0., 0)]
        while queue:
            cost, i = heapq.heappop(queue)
            if cost > costs[i] + EPS:
                continue
            if i == 1:
                break
            for j, point in enumerate(nodes):
                if j == i or not self.visible(nodes[i], point):
                    continue
                value = cost + math.dist(nodes[i], point)
                if value < costs.get(j, math.inf) - EPS:
                    costs[j], previous[j] = value, i
                    heapq.heappush(queue, (value, j))
        path, i = [], 1
        while True:
            path.append(nodes[i])
            if i == 0:
                break
            i = previous[i]
        return list(reversed(path))


def cuts(g):
    # Same conservative rounding as the design; no epsilon discount.
    return np.ceil(g * 1.15 + 2).astype(int)


def assign(g, c, a, b, cap=16, objective='cut'):
    primary, secondary = (c, g) if objective == 'cut' else (g, c)
    order = np.lexsort((secondary[a] - secondary[b], primary[a] - primary[b]))
    options = []
    for n in range(24 - cap, cap + 1):
        own = np.full(24, b, dtype=int)
        own[order[:n]] = a
        geo = float(g[own, np.arange(24)].sum())
        cut = int(c[own, np.arange(24)].sum())
        options.append((cut if objective == 'cut' else geo, geo if objective == 'cut' else cut, n, own, geo, cut))
    v = min(options, key=lambda row: row[:3])
    return dict(a=a, b=b, owners=v[3], geometric_m=v[4], cut_m=v[5], count_a=v[2], count_b=24-v[2])


def verify_dp(g, c, a, b, chosen, cap=16, objective='cut'):
    states = {0: (0., 0.)}
    for j in range(24):
        new = {}
        for count, value in states.items():
            for owner, na in [(a, count + 1), (b, count)]:
                if na > cap or j + 1 - na > cap:
                    continue
                delta = (c[owner, j], g[owner, j]) if objective == 'cut' else (g[owner, j], c[owner, j])
                candidate = (value[0] + delta[0], value[1] + delta[1])
                if na not in new or candidate < new[na]:
                    new[na] = candidate
        states = new
    optimum = min(states.values())
    actual = (chosen['cut_m'], chosen['geometric_m']) if objective == 'cut' else (chosen['geometric_m'], chosen['cut_m'])
    assert all(abs(x-y) < 1e-7 for x, y in zip(optimum, actual)), (optimum, actual)


def batch_best(g, c, cap=16, objective='cut', duplicates=False, keep=10):
    """Enumerate all site pairs, exact allocation per pair, bounded memory."""
    primary, secondary = (c, g) if objective == 'cut' else (g, c)
    pairs = np.array(list(itertools.combinations_with_replacement(range(len(g)), 2) if duplicates else itertools.combinations(range(len(g)), 2)))
    best = []
    counts = np.arange(24-cap, cap+1)
    for start in range(0, len(pairs), 4096):
        part = pairs[start:start+4096]
        aa, bb = part[:, 0], part[:, 1]
        dp, ds = primary[aa]-primary[bb], secondary[aa]-secondary[bb]
        order = np.lexsort((ds, dp), axis=1)
        ps = np.cumsum(np.take_along_axis(dp, order, axis=1), axis=1)[:, counts-1] + primary[bb].sum(axis=1)[:, None]
        ss = np.cumsum(np.take_along_axis(ds, order, axis=1), axis=1)[:, counts-1] + secondary[bb].sum(axis=1)[:, None]
        # Secondary tie-break follows the original objective, with tolerance for FP sums.
        minp = ps.min(axis=1)
        allowed = np.isclose(ps, minp[:, None], atol=1e-8, rtol=0)
        pos = np.argmin(np.where(allowed, ss, np.inf), axis=1)
        pv, sv = ps[np.arange(len(part)), pos], ss[np.arange(len(part)), pos]
        for k in np.lexsort((sv, pv))[:keep]:
            best.append((float(pv[k]), float(sv[k]), int(aa[k]), int(bb[k])))
        best.sort()
        best = best[:keep]
    return [assign(g, c, a, b, cap, objective) for _, _, a, b in best], len(pairs)


def public_assignment(v, sites, endpoints, geometry=None, cut_matrix=None):
    a, b = v['a'], v['b']
    out = {k: value for k, value in v.items() if k not in ['a', 'b', 'owners']}
    out.update(site_ids=[sites[a]['id'], sites[b]['id']], sites=[sites[a], sites[b]],
               endpoint_assignment={e['id']: sites[int(owner)]['id'] for e, owner in zip(endpoints, v['owners'])},
               switches=[])
    for i in [a, b]:
        selected = [e for e, owner in zip(endpoints, v['owners']) if owner == i]
        out['switches'].append(dict(site_id=sites[i]['id'], count=len(selected), spare_ports=16-len(selected),
                                    ap_ids=[e['id'] for e in selected if e['kind']=='ap'],
                                    camera_ids=[e['id'] for e in selected if e['kind']=='camera']))
    if geometry is not None:
        out['cables'] = [dict(endpoint=e['id'], site_id=sites[int(owner)]['id'], geometric_m=float(geometry[owner, j]),
                             cut_m=int(cut_matrix[owner, j])) for j, (e, owner) in enumerate(zip(endpoints, v['owners']))]
    return out


def wall_segments(a):
    rooms = {r['id']: r['polygon'] for r in a['rooms']}
    op = {o['id']: o['rect_m'] for o in a['openings']}
    b1, b2, b3, d, en, living = [rooms[k] for k in ['B1','B2','B3','D','E','L']]
    xwall = (b2[1][0]+rooms['H'][0][0])/2
    north = (b1[2][1]+b2[0][1])/2
    south = (b3[4][1]+en[0][1])/2
    living_n = (d[2][1]+living[0][1])/2
    specs = [
        ('W1','B1/B2 dry partition','wall_B1_S_left',[b1[0][0],north],[b2[1][0],north],'B1',False),
        ('W2','B2/H dry partition before D02','wall_B2_E',[xwall,b2[1][1]],[xwall,op['D02'][1]],'B2',False),
        ('W3','B2/B3 dry wardrobe backing','wall_B2_B3',[b3[0][0],(b2[-1][1]+b3[0][1])/2],[b3[1][0],(b2[-1][1]+b3[0][1])/2],'B3',True),
        ('W4','B3/D dry partition after D03','wall_B3_E',[xwall,d[0][1]],[xwall,b3[4][1]],'B3',False),
        ('W5','B3/E internal part of south partition','wall_B3_S_right',[en[0][0],south],[b3[4][0],south],'B3',False),
        ('W6','E/D to L solid middle pier','wall_living_N_mid',[op['A01'][2],living_n],[op['A02'][0],living_n],'D/E',False),
        ('W7','D/L solid partition right of A02','wall_living_N_right',[op['A02'][2],living_n],[living[1][0],living_n],'D',False),
    ]
    segments=[]
    for sid,name,wall,start,end,access,closet in specs:
        size=math.dist(start,end); direction=(np.array(end)-start)/size
        lo=(np.array(start)+direction*.2).tolist();hi=(np.array(end)-direction*.2).tolist()
        segments.append(dict(id=sid,name=name,source_wall=wall,source_file='home-floorplan-3d/floor_upper.py: WALLS',
                             raw_start_xz=start,raw_end_xz=end,start_xz=lo,end_xz=hi,length_m=size-.4,
                             end_clearance_m=.2,access_room=access,existing_wardrobe_context=closet,
                             buildability='Unverified. 0.20m along-wall end margin is a geometric filter, not clearance certification. No new closet is assumed.'))
    return segments


def sample_walls(segments, step=.1):
    sites=[];radius=0.
    for s in segments:
        n=math.ceil(s['length_m']/step)
        radius=max(radius,s['length_m']/n/2)
        for i in range(n+1):
            x,z=np.array(s['start_xz'])+(np.array(s['end_xz'])-s['start_xz'])*i/n
            sites.append(dict(id=f"{s['id']}_{i:03}",wall_id=s['id'],x=float(x),y=1.4,z=float(z),access_room=s['access_room']))
    return sites,radius


def main():
    source_names=['source/architecture.json','data/design.json','data/dual-design.json','data/dual-results.json']
    hashes={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in source_names}
    a,d,dual,old=[read(name) for name in source_names]
    model=IndependentDistances(a,d);sites=dual['candidates'];ends=d['endpoints'];g=model.geometric(sites);c=cuts(g)
    for row in old['candidate_cables']:
        i=next(i for i,s in enumerate(sites) if s['id']==row['candidate']);j=next(j for j,e in enumerate(ends) if e['id']==row['endpoint'])
        assert abs(g[i,j]-row['geometric_m'])<1e-7 and c[i,j]==row['cut_m']
    objectives=[]
    for i,j in itertools.combinations(range(8),2):
        geo=assign(g,c,i,j,objective='geometry');cut=assign(g,c,i,j)
        verify_dp(g,c,i,j,geo,objective='geometry');verify_dp(g,c,i,j,cut)
        base=next(q for q in old['pairs'] if q['id']==sites[i]['id']+'_'+sites[j]['id'])
        assert abs(geo['geometric_m']-base['copper_geometric_m'])<1e-7
        objectives.append(dict(pair_id=base['id'],geometric_objective_cut_m=geo['cut_m'],cut_objective_cut_m=cut['cut_m'],
                               geometric_objective_geometry_m=geo['geometric_m'],cut_objective_geometry_m=cut['geometric_m'],
                               cut_saving_m=geo['cut_m']-cut['cut_m'],cut_objective_count_a=cut['count_a'],cut_objective_count_b=cut['count_b']))
    reserves=[]
    for spare in range(5):
        for objective in ['cut','geometry']:
            winner,_=batch_best(g,c,16-spare,objective,keep=1)
            v=winner[0];verify_dp(g,c,v['a'],v['b'],v,16-spare,objective)
            main=assign(g,c,1,2,16-spare,objective)
            reserves.append(dict(min_spare_each=spare,objective=objective,best=public_assignment(v,sites,ends),main_v2_v3=public_assignment(main,sites,ends)))
    heights=[]
    for h in np.round(np.arange(1.,1.801,.1),2):
        gh=g+1.4-h;ch=cuts(gh);best,_=batch_best(gh,ch,keep=1)
        v=assign(gh,ch,1,2)
        heights.append(dict(height_m=float(h),main_geometry_m=v['geometric_m'],main_cut_m=v['cut_m'],main_count_a=v['count_a'],main_count_b=v['count_b'],
                            best_pair=[sites[best[0]['a']]['id'],sites[best[0]['b']]['id']],best_cut_m=best[0]['cut_m']))
    segments=wall_segments(a);wall_sites,radius=sample_walls(segments)
    wg=model.geometric(wall_sites);wc=cuts(wg)
    wall_best,n_pairs=batch_best(wg,wc,keep=8);wall_geo,_=batch_best(wg,wc,objective='geometry',keep=3)
    wv=wall_best[0];verify_dp(wg,wc,wv['a'],wv['b'],wv)
    # Certified model bounds on the continuous union of these seven wall segments.
    # Every continuous site is within radius of a sample along its wall; this
    # linking wall segment lies inside the attic. Distance changes <= radius.
    wlower=wg-radius;wlowercuts=np.ceil(wlower*1.15+2-1e-10).astype(int)
    lbcut,_=batch_best(wlower,wlowercuts,duplicates=True,keep=1)
    lbgeo,_=batch_best(wlower,wlowercuts,objective='geometry',duplicates=True,keep=1)
    # Refine every sampled internal segment, not just the winning walls.
    winning_walls={s['id'] for s in segments}
    fine_sites,fine_radius=sample_walls(segments,.01)
    fg=model.geometric(fine_sites);fc=cuts(fg)
    refined,_=batch_best(fg,fc,keep=3);refined_geo,_=batch_best(fg,fc,objective='geometry',keep=1)
    for v in [refined[0],refined_geo[0]]:verify_dp(fg,fc,v['a'],v['b'],v,objective='cut' if v is refined[0] else 'geometry')
    fine_lower=fg-fine_radius
    fine_lower_cut=np.ceil(fine_lower*1.15+2-1e-10).astype(int)
    fine_lb,_=batch_best(fine_lower,fine_lower_cut,duplicates=True,keep=1)
    fine_geo_lb,_=batch_best(fine_lower,fine_lower_cut,objective='geometry',duplicates=True,keep=1)
    base_pair=next(q for q in old['pairs'] if q['id']=='V2_V3')
    group_a=np.array([base_pair['endpoint_assignment'][e['id']]=='V2' for e in ends])
    fixed_results=[]
    for objective in ['cut','geometry']:
        selected=[]
        for mask in [group_a,~group_a]:
            sumc=fc[:,mask].sum(axis=1);sumg=fg[:,mask].sum(axis=1)
            selected.append(int(np.lexsort((sumg,sumc) if objective=='cut' else (sumc,sumg))[0]))
        ia,ib=selected;owners=np.where(group_a,ia,ib)
        fixed_v=dict(a=ia,b=ib,owners=owners,geometric_m=float(fg[owners,np.arange(24)].sum()),cut_m=int(fc[owners,np.arange(24)].sum()),count_a=11,count_b=13)
        fixed_results.append(dict(objective=objective,**public_assignment(fixed_v,fine_sites,ends,fg,fc)))
    height_pairs=[]
    for ha in np.round(np.arange(1.,1.801,.1),2):
        for hb in np.round(np.arange(1.,1.801,.1),2):
            gh=g[[1,2]].copy();gh[0]+=1.4-ha;gh[1]+=1.4-hb;ch=cuts(gh)
            hv=assign(gh,ch,0,1)
            height_pairs.append(dict(v2_height_m=float(ha),v3_height_m=float(hb),cut_m=hv['cut_m'],geometric_m=hv['geometric_m'],v2_count=hv['count_a'],v3_count=hv['count_b']))
    dense_heights=[]
    for height in [1.,1.4,1.8]:
        hg=fg+1.4-height;hc=cuts(hg);hb,_=batch_best(hg,hc,keep=1)
        height_sites=[dict(site,y=height) for site in fine_sites]
        dense_heights.append(dict(height_m=height,**public_assignment(hb[0],height_sites,ends,hg,hc)))
    wall_reserve=[]
    for spare in [2,3,4]:
        best,_=batch_best(wg,wc,16-spare,keep=1)
        wall_reserve.append(dict(min_spare_each=spare,best=public_assignment(best[0],wall_sites,ends)))
    # A global geometric relaxation: anywhere in the anchor bounding rectangle,
    # fixed mounting height 1.4m; Euclidean paths ignore attic corners/walls.
    # Centres cover all plane optima because projection into the convex anchor
    # hull cannot increase any Euclidean distance.  Cell-radius subtraction
    # makes this a lower bound, never an asserted feasible installation.
    low=model.anchors.min(axis=0);high=model.anchors.max(axis=0);step=.5
    nx,nz=np.ceil((high-low)/step).astype(int);dx,dz=(high-low)/[nx,nz]
    cells=np.array([[low[0]+(i+.5)*dx,low[1]+(j+.5)*dz] for i in range(nx) for j in range(nz)])
    cell_radius=math.hypot(dx,dz)/2
    plane_dist=np.maximum(0,np.linalg.norm(cells[:,None,:]-model.anchors[None,:,:],axis=2)-cell_radius)
    plane_g=plane_dist+1.6+model.fixed
    plane_c=np.ceil(plane_g*1.15+2-1e-10).astype(int)
    plane_lb,npairs=batch_best(plane_g,plane_c,duplicates=True,keep=1)
    plane_geolb,_=batch_best(plane_g,plane_c,objective='geometry',duplicates=True,keep=1)
    garage=[];garage_indices=[j for j,e in enumerate(ends) if e['floor']=='garage']
    for delta in [-3,-1,0,1,3,5,10]:
        shifted=g.copy();shifted[:,garage_indices]+=delta;sc=cuts(shifted)
        bv,_=batch_best(shifted,sc,keep=1);mv=assign(shifted,sc,1,2)
        garage.append(dict(shared_outdoor_delta_m=delta,total_geometry_delta_m=4*delta,total_unrounded_design_delta_m=4.6*delta,
                           main_cut_m=mv['cut_m'],best_cut_m=bv[0]['cut_m'],best_pair=[sites[bv[0]['a']]['id'],sites[bv[0]['b']]['id']]))
    roofmoves=[];oldroof=np.array(model.roof['roof_entry_xz']);nextroof=np.array(model.roof['outdoor_route_xyz'][1]);oldroofleg=math.dist(model.roof['roof_entry_xyz'],nextroof)
    oldrd=model.distances([[s['x'],s['z']] for s in sites],[oldroof])[:,0]
    for dx in [-.4,-.2,0,.2,.4]:
        for dz in [-.4,-.2,0,.2,.4]:
            anchor=oldroof+[dx,dz]
            if not model.poly.covers(Point(anchor)):continue
            nd=model.distances([[s['x'],s['z']] for s in sites],[anchor])[:,0]
            roofdelta=math.dist([anchor[0],4.2,anchor[1]],nextroof)-oldroofleg
            changed=g.copy();changed[:,garage_indices]+=(nd-oldrd+roofdelta)[:,None];nc=cuts(changed)
            bv,_=batch_best(changed,nc,keep=1);mv=assign(changed,nc,1,2)
            roofmoves.append(dict(roof_entry_x=float(anchor[0]),roof_entry_z=float(anchor[1]),main_cut_m=mv['cut_m'],main_geometry_m=mv['geometric_m'],
                                  best_pair=[sites[bv[0]['a']]['id'],sites[bv[0]['b']]['id']],best_cut_m=bv[0]['cut_m']))
    mainpair=next(q for q in old['pairs'] if q['id']=='V2_V3')
    ingress=[]
    for root in ['V2','V3']:
        i=next(i for i,s in enumerate(sites) if s['id']==root)
        shedrow=next(q['shed_uplink'] for q in old['pairs'] if q['entry_switch_id']==root)
        sw=next(s for s in mainpair['switches'] if s['id']==root);other=next(s for s in mainpair['switches'] if s['id']!=root)
        ingress.append(dict(entry_switch=root,shed_fiber_geometric_m=shedrow['geometric_m'],shed_fiber_cut_m=shedrow['cut_m'],
                            inter_fiber_cut_m=15,dc_one_way_m=65,local_endpoint_count=sw['rj45_used'],transit_endpoint_count=other['rj45_used'],
                            local_ap_ids=sw['ap_ids'],local_camera_ids=sw['camera_ids'],
                            root_switch_failure_shed_disconnected_endpoints=24,second_switch_failure_shed_disconnected_endpoints=other['rj45_used'],
                            second_switch_failure_still_shed_connected_endpoints=sw['rj45_used']))
    result=dict(schema='house-fiber-atlas.deep-route-analysis.v1',source_sha256=hashes,endpoint_count=24,
                method=dict(distance_engine='Independent corner graph + Floyd-Warshall; visibility at each end; lower garage perimeter measured independently.',
                            allocation='Exact two-bin sorted cost differences with independent dynamic programming checks.',
                            cut_objective='Minimize sum ceil(1.15*full_geometry+2), then total geometry.',
                            physical_status='All sites and roof heights are provisional. Bounds certify this mathematical model only, not buildability or PoE.'),
                objective_comparison=objectives,reserve_sensitivity=reserves,height_sensitivity=heights,asymmetric_height_sensitivity=height_pairs,wall_segments=segments,
                dense_wall_search=dict(step_max_m=.1,sites=len(wall_sites),distinct_pairs=n_pairs,height_m=1.4,
                                       winners=[public_assignment(v,wall_sites,ends,wg,wc) for v in wall_best],
                                       geometric_winner=public_assignment(wall_geo[0],wall_sites,ends,wg,wc),
                                       continuous_model_bounds=dict(coverage_radius_m=fine_radius,cut_lower_bound_m=fine_lb[0]['cut_m'],geometric_lower_bound_m=fine_geo_lb[0]['geometric_m'],
                                                                    domain='Exactly the union of seven dry internal wall segments after0.20m end inset, atY1.4. Allows two same-cell sites; no building/PoE feasibility asserted.'),
                                       refined_step_max_m=.01,refined_wall_ids=sorted(winning_walls),refined_site_count=len(fine_sites),
                                       refined_winners=[public_assignment(v,fine_sites,ends,fg,fc) for v in refined],
                                       refined_geometric_winner=public_assignment(refined_geo[0],fine_sites,ends,fg,fc),reserve_sensitivity=wall_reserve,
                                       fixed_baseline_assignment=fixed_results,height_sensitivity=dense_heights),
                unrestricted_model_lower_bound=dict(height_m=1.4,cell_step_max_m=.5,cell_radius_m=cell_radius,cell_count=len(cells),cell_pair_count=npairs,
                                                      cut_lower_bound_m=plane_lb[0]['cut_m'],geometric_lower_bound_m=plane_geolb[0]['geometric_m'],
                                                      method='Euclidean plane relaxation, rectangular cell cover with radius subtraction, capacity16 each; not a feasible placement or exact continuous optimum.'),
                garage_sensitivity=garage,roof_entry_sensitivity=roofmoves,ingress_tradeoff=ingress,
                limitations=['Seven internal wall segments are a deliberate architectural subset, not every buildable wall.',
                             'A low mounting position increases cable length; a high one may impair service access or cooling. Only length is optimized.',
                             'Power grouping and all unconfirmed loads require a new electrical check after any assignment or feeder-length change.',
                             'No RF benefit is inferred. No running network or home automation state is read or changed.'])
    # Export full route drawings for the refined cut winner using the independent
    # attic path engine; the unchanged endpoint tail is inherited and validated.
    best=result['dense_wall_search']['refined_winners'][0]
    # Materials are deliberately not summed into a fictitious cross-material cost.
    old_f=mainpair['shed_uplink'];outside_fixed=old_f['geometric_m']-old_f['attic_m']-old_f['house_up_m']
    def materials(plan,height=1.4):
        entries=[]
        for site in plan['sites']:
            attic=float(model.distances([[site['x'],site['z']]],[d['fiber']['exit_xz']])[0,0])
            geo=attic+3-height+outside_fixed
            entries.append(dict(site_id=site['id'],shed_route_geometric_m=geo,shed_fiber_cut_m=math.ceil(geo*1.15+6),dc_one_way_m=math.ceil(geo*1.15+2)))
        left,right=plan['sites'];inter=float(model.distances([[left['x'],left['z']]],[[right['x'],right['z']]])[0,0])+6-2*height
        root=min(entries,key=lambda x:x['shed_route_geometric_m'])
        return dict(copper_cut_m=plan['cut_m'],shed_entry_site_id=root['site_id'],shed_fiber_cut_m=root['shed_fiber_cut_m'],
                    inter_fiber_geometric_m=inter,inter_fiber_cut_m=math.ceil(inter*1.15+6),independent_dc_feeders=entries,
                    total_dc_one_way_m=sum(e['dc_one_way_m'] for e in entries),assignment_power_status='Not approved. Requires electrical check; no measured load is assumed.')
    for plan in result['dense_wall_search']['refined_winners']+[result['dense_wall_search']['refined_geometric_winner']]+fixed_results:
        plan['materials']=materials(plan)
    for plan in dense_heights:plan['materials']=materials(plan,plan['height_m'])
    for row in heights:
        row['materials']=materials(dict(sites=[dict(sites[i],y=row['height_m']) for i in [1,2]],cut_m=row['main_cut_m']),row['height_m'])
    result['physical_context']=[
        dict(asset='office_bed',source='home-floorplan-3d/model-data.json inventory',position_xz=[2.4,12.73],width_m=1.64,depth_m=2.12,rotation_deg=180,
             modeled_east_edge_x=3.22,modeled_clearance_to_B3_inner_wall_m=0.09404536082474269,
             implication='Both275m B3 locations lie along the bed. About9cm model gap does not provide a service aisle; wall access and protrusion are materially worse than at the entry. Photo estimates, not measurements.'),
        dict(asset='bedroom_wall_vent',source='home-floorplan-3d/model-data.json inventory',position_xyz=[3.289,.13,6.42],
             implication='The proposed B2 cut minimum atZ6.438 lies nearly above the low wall grille. Hidden duct direction is unknown; do not treat the cavity as clear.'),
    ]
    result['conclusions']=[
        'V2/V3 remains best among the original8 locations for both the exact cut and geometric objectives;282m.',
        'Continuous placement on seven selected dry internal wall segments can reach275m atY1.4; the restricted-model cut lower bound is also275m. This is not a claim about all buildable house locations.',
        '275m is possible with the unchanged11+13 endpoint assignment andC06 on the southern switch, but requires moving along the bed and one metre more southern DC cable.',
        'At originalV2/V3 X/Z, raising both connection heights from1.4 to1.8 saves9.6m actual cable path and14m of individually rounded cuts; service access and ventilation still govern.',
        'Common garage outdoor-length errors change total length strongly but cannot change the geometric assignment: each cable receives the same endpoint-specific additive constant.',
        'ChoosingV3 instead ofV2 as shed ingress costs5m more cut fiber and preserves the13 localV3 endpoints ifV2 fails; rootV3 failure still disconnects all24 from shed.',
    ]
    # Rounded-length gains must be assessed against uncertain installation position.
    jitter=[]
    for da in [-.1,0,.1]:
        for db in [-.1,0,.1]:
            js=[dict(s) for s in best['sites']];js[0]['z']+=da;js[1]['z']+=db
            jg=model.geometric(js);jc=cuts(jg);jv=assign(jg,jc,0,1)
            jitter.append(dict(first_site_z_delta_m=da,second_site_z_delta_m=db,cut_m=jv['cut_m'],geometric_m=jv['geometric_m']))
    result['dense_wall_search']['position_jitter']=jitter
    template={row['endpoint']:row for row in mainpair['cables']}
    def populate_routes(plan):
        rows=[]
        for row in plan['cables']:
            site=next(s for s in plan['sites'] if s['id']==row['site_id']);j=next(j for j,e in enumerate(ends) if e['id']==row['endpoint'])
            attic=model.actual_path([site['x'],site['z']],model.anchors[j]);base=template[row['endpoint']]
            tail=base['route_xyz'][1+len(base['path_xz']):]
            route=[[site['x'],site['y'],site['z']]]+[[x,3.,z] for x,z in attic]+tail
            assert abs(path_length(route)-row['geometric_m'])<1e-7
            row.update(path_xz=attic,route_xyz=route)
            rows += [dict(endpoint=row['endpoint'],site_id=row['site_id'],vertex=i,x_m=v[0],y_m=v[1],z_m=v[2]) for i,v in enumerate(route)]
        return rows
    route_rows=populate_routes(best)
    fixed_routes=populate_routes(fixed_results[0])
    for name,h in hashes.items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==h
    csv_out('objective-comparison',objectives);csv_out('height-sensitivity',heights);csv_out('wall-segments',segments)
    csv_out('asymmetric-heights',height_pairs);csv_out('position-jitter',jitter)
    csv_out('garage-sensitivity',garage);csv_out('roof-entry-sensitivity',roofmoves);csv_out('ingress',ingress)
    csv_out('refined-cables',best['cables']);csv_out('refined-route-vertices',route_rows)
    csv_out('fixed-assignment-cables',fixed_results[0]['cables'])
    csv_out('fixed-assignment-route-vertices',fixed_routes)
    csv_out('reserve-sensitivity',[dict(min_spare_each=x['min_spare_each'],objective=x['objective'],best_pair=x['best']['site_ids'],best_cut_m=x['best']['cut_m'],
                                       main_cut_m=x['main_v2_v3']['cut_m'],main_geometry_m=x['main_v2_v3']['geometric_m'],main_counts=[x['main_v2_v3']['count_a'],x['main_v2_v3']['count_b']]) for x in reserves])
    (ROOT/'data/deep-route-analysis.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    report=f'''# Independent review of two house switch locations

The current V2/V3 locations remain a reasonable installation choice, but **282 m cannot be claimed as the minimum across all walls**. Among the original eight sites they are best for both full geometric length and total cut length. A denser search along dry internal walls found **275 m**; the benefit is only **2.15–2.43 m of actual route**, with the remaining difference arising from rounding each cable. The new sites complicate access, lengthen power feeders and require another PoE assessment.

All coordinates, roof elevations and furniture in this study come from the HA 3d model and photo estimates. This review does not turn them into field measurements. The original design/results, calculation scripts and live network were not changed.

## What was calculated independently

The script `scripts/deep_route_analysis.py` constructs a separate visibility graph of attic corners and solves it using Floyd–Warshall. The lower garage perimeter and fixed tails were recalculated separately. All 192 original candidate routes matched the saved model within 10⁻⁷ m.

Assignment of 24 lines to two switches is solved exactly by sorting cost differences for every permitted port count. Results for the original 28 pairs and selected new solutions were also checked by dynamic programming. The cut objective minimizes `Σ ceil(1.15 × geometry + 2)`; the geometric objective minimizes the sum of full route lengths. These objectives differ.

For six secondary pairs, direct cut minimization saves 1–2 m compared with the geometric assignment: V1/V4, V1/V6, V2/V7, V4/V5, V4/V6, V6/V8. The winner of the original shortlist, **V2/V3, 282 m**, does not change. Thus the previous calculation is valid as geometric optimization followed by cut-length ranking, but not as direct cut-length optimization for each pair.

## Dense wall search

Seven segments supported by `floor_upper.py: WALLS` and room geometry were examined: `wall_B1_S_left` between B1/B2, `wall_B2_E` before D02, the dry rear niche wall `wall_B2_B3`, `wall_B3_E` on the dining-room side after D03, the internal part of `wall_B3_S_right` on the entrance side, `wall_living_N_mid`, and the internal part of `wall_living_N_right`.

Exterior walls, wet partitions and the kitchen side were excluded. A 0.20 m margin was left at each end of every wall segment; this is a geometric filter, not a verified compartment clearance. Only W3 lies in an existing wardrobe; no additional existing wardrobes are assumed.

The initial spacing of ≤0.10 m produced {len(wall_sites)} sites and {n_pairs:,} pairs. Refining all seven segments to ≤0.01 m produced {len(fine_sites)} sites and {len(fine_sites)*(len(fine_sites)-1)//2:,} pairs. At Y=1.40 m the search found:

- **Free assignment, 275 m:** B2 X=3.375974; Z=6.438377; B3 X=3.375974; Z=13.232528. 12 ports each; C06 moves to B2. Geometry 190.819 m. Fiber with entry through B2: 34+18 m. DC: 30+37 m. Relative to baseline: −7 m Ethernet, +3 m internal fiber, +2 m DC.
- **Keep the current assignment, 275 m:** B2 X=3.375974; Z=6.438377; B3 X=3.375974; Z=12.402871. 11+13 and C06→B3 remain. Geometry 191.102 m. Fiber through B2: 34+17 m. DC: 30+36 m. Relative to baseline: −7 m Ethernet, +2 m internal fiber, +1 m DC.
- **Minimum actual geometry on the grid:** 190.678 m near B2 Z=6.129275/B3 Z=12.992627, but 281 m cut length. This illustrates why the two objectives must not be conflated.

A lower bound was constructed for continuous placement on this restricted set of walls: each segment is covered by its nearest grid points within radius ≤{fine_radius:.6f} m; this radius is subtracted from each assignment cost and the assignment problem is then solved exactly. The cut-length lower bound of **{fine_lb[0]['cut_m']} m** matches the 275 m solution. Within these specific seven segments, the 1.40 m height and the current route model, a shorter cut total is not possible. This does not prove a global construction optimum for the house.

A less restricted Euclidean model allows placement anywhere in a rectangle above the floor and ignores attic corners. Coverage by 533 cells yielded only a lower bound of **266 m** / 182.081 m geometric length. This is a mathematical reference, not an achievable installation proposal or the exact minimum of the unrestricted model.

## Why 275 m does not automatically replace the installation choice

In the inventory, `office_bed` is centered at (2.40; 12.73), with width 1.64 m and depth 2.12 m. Its eastern edge is near X3.22 and the internal wall is at X3.314: the model leaves about 9 cm. Both new southern sites lie beside the bed. Door access, enclosure projection and ventilation are worse than at the original V3 near the entrance; actual furniture movement or access verification is required. This estimate uses the source furniture model, not a measured clearance.

The new B2 site at Z6.438 almost matches the longitudinal coordinate of the low `bedroom_wall_vent` grille at Z6.42. The hidden duct direction is unknown. The wall drawing cannot establish that this cavity is empty.

Just nine tested ±10 cm perturbations of the two free-assignment 275 m sites already produce **275–278 m** cut totals with little change in geometry. The nominal 275 m result must not be turned into centimeter-level installation marks before surveying.

## Port reserves and height

Requiring at least 0, 1, 2 or 3 spare RJ45 ports on each switch preserves the original 11+13 allocation and 282 m. At least 4 spare ports requires 12+12: moving C06 gives the same 282 m but changes the PoE load. At least 5 is impossible: two 16-port devices would leave only 22 usable ports for 24 lines.

At the original X/Z coordinates, common heights of 1.0–1.8 m in 0.1 m steps and 81 independent height combinations were tested. With both at 1.0 m: 291 m cut length; 1.4 m: 282 m; 1.8 m: 268 m. V2/V3 remain the winner among the original eight sites at all nine common heights. Raising both connections by 0.40 m shortens actual route length by exactly 24×0.40=9.60 m; the 14 m cut-length jump comes from individual rounding. Entry fiber through V2 remains 34 m, internal fiber falls from 15→14 m, and rounded DC lengths remain 30+35 m.

The dense grid at height 1.8 m found 264 m (B2 Z≈5.970; B3 Z≈12.583), but furniture, access and power-distribution questions remain. The cable objective always prefers maximum height because all lines first rise into the attic. It does not optimize service access, heat or interior appearance.

## Roof and garage uncertainty

All four garage lines still use separate cables along the exterior route and R1; the active vent pipe is not used as a cable duct. A common addition δ to the exterior route adds **4δ m of geometry** and **4.6δ m before rounding**. This is the same constant for every assignment, so it does not affect the geometric choice of switch or site.

Rounding makes cut lengths change in steps: +1 m of exterior route changes the original 282 m to 289 m; +3 m gives 297 m; +5 m gives 305 m. V2/V3 remain the best original pair for the tested δ from −3 to +10 m. A separate set of 25 tests moving R1 within ±0.4 m in X/Z and recalculating the roof leg produced 278–289 m and the same winner. These tests do not reconstruct the unknown roof shape; measuring the exterior route matters more than saving a few rounded meters indoors.

## Where the single fiber from the shed should enter

At the original sites, entry through V2 minimizes the shed fiber cut: 34 m. Entry through V3 requires 39 m, or **5 m more fiber**; the internal link remains 15 m and the separate 30+35 m DC feeders do not change. Minimizing fiber alone does not optimize device criticality.

If root V3 remains powered, failure of V2 leaves V3 with shed access for 13 local lines, including all four garage lines, two southern APs and six cameras. With V2 as root, its failure disconnects all 24 lines from the shed, including the operational V3. Symmetrically, failure of root V3 when entry is through it disconnects all 24 from the shed; this is not redundancy. The second fiber remains only between the house switches. Garage priority may justify the additional 5 m of fiber, but failure rates and critical services are unspecified, so no probabilistic advantage is calculated.

## Practical conclusion

Keeping the original V2/V3 areas is justified: they are the best sites on the initial shortlist, provide easier access and require shorter power feeders than the 275 m alternatives. Choose the exact cavity and height after inspecting studs, ductwork, the bed and access doors. Routes can be refined within a confirmed clear zone, but equipment should not be moved beside the bed to save 7 m of rounded copper. If garage access matters more than minimum fiber use, V3 entry has a clear cost of 39 rather than 34 m and a clear failure pattern.

Any relocation requires rechecking the electrical model with the new DC feeders and PoE assignment. These lengths do not approve electrical installation, PoE or thermal performance.

## Reproduction and data

Run: `.venv-atlas/bin/python scripts/deep_route_analysis.py`. It writes only `data/deep-route-analysis.json`, this note and `exports/deep-route-*.csv`. Hashes of four source files are checked before and after calculation. JSON contains separate results for objectives, port reserves, height, walls, materials, roof and entry; CSVs provide values for further analysis. Full XYZ routes for the free-assignment 275 m option were length-checked against the independent matrix; the fixed 11+13 assignment has its own schedule.
'''
    report=re.sub(r'(?<=[\u0410-\u042f\u0430-\u044f\u0401\u0451])(?=[0-9])|(?<=[0-9])(?=[\u0410-\u042f\u0430-\u044f\u0401\u0451])',' ',report)
    (ROOT/'research/deep-route-analysis.md').write_text(report)
    print(json.dumps(dict(objective_improvements=[x for x in objectives if x['cut_saving_m']],main_height=heights,
                          dense_best={k:v for k,v in best.items() if k not in ['cables','endpoint_assignment']},
                          fixed_assignment=[{k:v for k,v in x.items() if k not in ['cables','endpoint_assignment']} for x in fixed_results],
                          bounds=result['dense_wall_search']['continuous_model_bounds'],plane_bound=result['unrestricted_model_lower_bound']),ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
