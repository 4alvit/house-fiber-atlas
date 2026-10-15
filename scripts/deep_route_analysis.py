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
    report=f'''# Независимая проверка размещения двух домашних свитчей

Текущие V2/V3 остаются разумным монтажным выбором, но утверждать, что **282 м — минимум по всем стенам**, нельзя. Среди исходных восьми точек они лучшие и по полной геометрии, и по сумме нарезки. Более плотный поиск на сухих внутренних стенах нашёл **275 м**; преимущество составляет только **2,15–2,43 м фактического пути**, а оставшаяся разница возникает из округления каждого кабеля. Новые точки осложняют доступ, удлиняют питание и требуют новой проверки PoE.

Все координаты, кровельные отметки и мебель в этой работе — модель из HA 3d и фотооценки. Проверка не превращает их в натурные размеры. Исходные design/results, скрипты расчёта и работающая сеть не изменены.

## Что вычислено независимо

Скрипт `scripts/deep_route_analysis.py` строит отдельный граф видимости углов чердака и решает его алгоритмом Флойда—Уоршелла. Нижний гаражный периметр и фиксированные хвосты пересчитаны отдельно. Все 192 исходные кандидатные трассы совпали с сохранённой моделью с погрешностью менее10⁻⁷ м.

Назначение24 линий двум свитчам решается точно: сортировка разностей стоимости для каждого допустимого числа портов. Результаты исходных28 пар и выбранных новых решений дополнительно проверены динамическим программированием. Для нарезки минимизируется `Σ ceil(1,15 × геометрия + 2)`, для геометрии — сумма самих полных путей. Эти цели различаются.

В шести второстепенных парах прямой минимум нарезки экономит1–2 м по сравнению с геометрическим назначением: V1/V4, V1/V6, V2/V7, V4/V5, V4/V6, V6/V8. Победитель исходного списка **V2/V3,282 м** не меняется. Поэтому прежний расчёт корректен как геометрическая оптимизация с последующим рейтингом по отрезкам, но не как непосредственная оптимизация нарезки каждой пары.

## Плотный поиск стен

Исследованы семь участков, подтверждённых `floor_upper.py: WALLS` и геометрией комнат: `wall_B1_S_left` между B1/B2, `wall_B2_E` перед D02, сухая задняя стенка ниши `wall_B2_B3`, `wall_B3_E` со стороны столовой после D03, внутренняя часть `wall_B3_S_right` со стороны входа, `wall_living_N_mid`, внутренняя часть `wall_living_N_right`.

Исключены наружные стены, мокрые перегородки и кухонная сторона. По концам каждого простенка оставлено0,20 м; это фильтр геометрии, а не подтверждённый габарит монтажного отсека. В существующий шкаф попадает только W3; никаких новых «существующих шкафов» не предполагается.

Первый шаг≤0,10 м дал{len(wall_sites)} точек и{n_pairs:,} пар. Уточнение всех семи простенков шагом≤0,01 м дало{len(fine_sites)} точек и{len(fine_sites)*(len(fine_sites)-1)//2:,} пар. При Y=1,40 м найдены:

- **Свободное назначение,275 м:** B2 X=3,375974;Z=6,438377; B3 X=3,375974;Z=13,232528. По12 портов; C06 переходит в B2. Геометрия190,819 м. Оптика при входе через B2:34+18 м. DC:30+37 м. Относительно исходного:−7 м Ethernet,+3 м внутренней оптики,+2 м DC.
- **Сохранить нынешнее назначение,275 м:** B2 X=3,375974;Z=6,438377; B3 X=3,375974;Z=12,402871. Остаются11+13 и C06→B3. Геометрия191,102 м. Оптика через B2:34+17 м. DC:30+36 м. Относительно исходного:−7 м Ethernet,+2 м внутренней оптики,+1 м DC.
- **Минимум фактической геометрии на сетке:**190,678 м около B2 Z=6,129275/B3 Z=12,992627, но нарезка281 м. Это наглядно показывает, почему нельзя смешивать две цели.

Для непрерывного положения на этой ограниченной совокупности стен построена нижняя граница: каждый отрезок покрыт ближайшими точками сетки с радиусом≤{fine_radius:.6f} м, из стоимости каждого назначения вычтен этот радиус, затем точно решена задача распределения. Нижняя граница нарезки **{fine_lb[0]['cut_m']} м** совпала с найденными275 м. В рамках именно этих семи отрезков, высоты1,40 м и текущей модели путей меньшая нарезка не получается. Это не доказательство глобального строительного оптимума дома.

Более свободная евклидова модель допускает установку в любой точке прямоугольника над этажом и игнорирует углы чердака. Покрытие533 ячейками дало только нижнюю границу **266 м** /182,081 м геометрии. Это математический ориентир, не достижимое проектное предложение и не точный минимум свободной модели.

## Почему275 м не заменяют монтажное решение автоматически

В инвентаре `office_bed` имеет центр(2,40;12,73), ширину1,64 м и глубину2,12 м. Его восточный край околоX3,22 при внутренней стенеX3,314: модель оставляет около9 см. Обе новые южные точки идут вдоль кровати. Доступ к дверце, выступающий корпус и вентиляция хуже, чем у исходного V3 возле входа; требуется реальная перестановка или проверка доступа. Это оценка по исходной мебели, не замер прохода.

Новая точка B2 Z6,438 почти совпадает по продольной координате с низкой решёткой `bedroom_wall_vent` Z6,42. Направление скрытого воздуховода неизвестно. Нельзя считать этот отсек пустым по рисунку стены.

Только девять проверенных смещений обоих свободных275-м мест на±10 см уже дают **275–278 м** нарезки при малом изменении геометрии. Номинальные275 м не следует превращать в сантиметровую монтажную разметку до обмера.

## Запас портов и высота

Требование не менее0,1,2 или3 свободных RJ45 на каждом сохраняет исходные11+13 и282 м. Не менее4 свободных требует12+12: перенос C06 даёт те же282 м, но изменяет PoE-нагрузку. Не менее5 невозможно: два16-портовых устройства оставят только22 рабочих порта при24 линиях.

По исходным X/Z проверены общие высоты1,0–1,8 м с шагом0,1 и81 сочетание раздельных высот. При обеих высотах1,0 м:291 м нарезки;1,4 м:282 м;1,8 м:268 м. V2/V3 остаются победителями восьми исходных точек во всех девяти общих высотах. Подъём обоих подключений на0,40 м сокращает реальный путь ровно24×0,40=9,60 м; скачок нарезки14 м обусловлен индивидуальным округлением. Входная оптика через V2 остаётся34 м, внутренняя сокращается15→14 м; округлённые DC остаются30+35 м.

На плотной сетке при высоте1,8 м найдено264 м (B2 Z≈5,970;B3 Z≈12,583), но сохраняются вопросы мебели, доступа и распределения мощности. Кабельная цель всегда предпочитает максимальную высоту, потому что все линии сначала поднимаются на чердак. Она не оптимизирует удобство обслуживания, тепло или интерьер.

## Неопределённость крыши и гаража

Все четыре гаражные линии по-прежнему идут отдельными кабелями через наружный маршрут и R1; действующая венттруба не используется как кабельный канал. Общая добавкаδ к наружному пути добавляет **4δ м геометрии** и **4,6δ м до округления**. Это одинаковая постоянная для каждого назначения, поэтому геометрический выбор свитча и места от неё не зависит.

Из-за округления нарезка меняется скачками: при+1 м наружного пути исходные282 м становятся289 м; при+3 м —297 м; при+5 м —305 м. Для проверенныхδ от−3 до+10 м V2/V3 остаются лучшей исходной парой. Отдельные25 тестов с перемещением R1 в пределах±0,4 м поX/Z с пересчётом кровельного плеча дали278–289 м и тот же победитель. Эти тесты не восстанавливают неизвестную форму крыши; натурная наружная трасса важнее экономии нескольких округлённых метров внутри.

## Куда вводить единственную оптику из шеда

Для исходных мест вход через V2 минимизирует шедовый оптический отрезок:34 м. Вход через V3 требует39 м, то есть **ещё5 м оптики**, внутренняя линия остаётся15 м, отдельные DC30+35 м не меняются. Сам по себе минимум оптики не оптимизирует критичность устройств.

Если корневойV3 остаётся запитан, отказV2 оставляет уV3 доступ к шеду для13 локальных линий: в том числе всех четырёх гаражных, двух южных AP и шести камер. При корневомV2 его отказ отключает от шеда все24 линии, включая работающийV3. Симметрично, отказ корневогоV3 при вводе через него отключает от шеда все24; это не резервирование. Второй оптический кабель остаётся только между домашними свитчами. Приоритет гаража может оправдать дополнительные5 м оптики, но частоты отказов и критические сервисы не заданы, поэтому вероятностное преимущество не вычисляется.

## Практический вывод

Сохранить исходные районы V2/V3 обоснованно: это лучшие места первоначального списка, более удобный доступ и более короткое питание, чем у275-м альтернатив. Точный выбор отсека и высоты следует делать после осмотра стоек, воздуховода, кровати и дверец. Внутри подтверждённо свободной зоны можно уточнить трассы, но не передвигать оборудование к кровати ради7 м округлённой меди. Если гараж важнее минимального расхода оптики, ввод вV3 имеет ясную цену39 вместо34 м и ясный характер отказов.

При любом переносе повторно проверить электрическую модель с новыми DC и назначением PoE. Приведённые метры не являются одобрением электромонтажа, PoE или теплового режима.

## Воспроизведение и данные

Запуск: `.venv-atlas/bin/python scripts/deep_route_analysis.py`. Он сохраняет только `data/deep-route-analysis.json`, эту записку и `exports/deep-route-*.csv`. Хеши четырёх исходных файлов проверяются до и после вычислений. В JSON доступны отдельные результаты целей, запаса портов, высоты, стен, материалов, крыши и ввода; CSV содержат значения для повторного анализа. Полные XYZ свободного275-м варианта сверены по длине с независимой матрицей; фиксированное11+13 назначение имеет отдельную ведомость.
'''
    report=re.sub(r'(?<=[А-Яа-яЁё])(?=[0-9])|(?<=[0-9])(?=[А-Яа-яЁё])',' ',report)
    (ROOT/'research/deep-route-analysis.md').write_text(report)
    print(json.dumps(dict(objective_improvements=[x for x in objectives if x['cut_saving_m']],main_height=heights,
                          dense_best={k:v for k,v in best.items() if k not in ['cables','endpoint_assignment']},
                          fixed_assignment=[{k:v for k,v in x.items() if k not in ['cables','endpoint_assignment']} for x in fixed_results],
                          bounds=result['dense_wall_search']['continuous_model_bounds'],plane_bound=result['unrestricted_model_lower_bound']),ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
