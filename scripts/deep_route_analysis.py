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

from routing_inputs import run, limit_samples


def vertical_rise(attic_height, mounting_height):
    return attic_height - mounting_height


def inter_site_length(horizontal_distance, attic_height, mounting_height):
    return horizontal_distance + 2 * attic_height - 2 * mounting_height


def plane_cells(low, high, step):
    nx,nz=np.ceil((high-low)/step).astype(int);dx,dz=(high-low)/[nx,nz]
    limit_samples(int(nx)*int(nz))
    cells=np.array([[low[0]+(i+.5)*dx,low[1]+(j+.5)*dz] for i in range(nx) for j in range(nz)])
    return cells,dx,dz


def build(root, context, approved):
    ROOT = root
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

        def geometric(self, sites, height=context['mount_height_m']):
            return self.distances([[c['x'], c['z']] for c in sites]) + context['attic_height_m'] - height + self.fixed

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
        for n in range(approved['endpoint_count'] - cap, cap + 1):
            own = np.full(approved['endpoint_count'], b, dtype=int)
            own[order[:n]] = a
            geo = float(g[own, np.arange(approved['endpoint_count'])].sum())
            cut = int(c[own, np.arange(approved['endpoint_count'])].sum())
            options.append((cut if objective == 'cut' else geo, geo if objective == 'cut' else cut, n, own, geo, cut))
        v = min(options, key=lambda row: row[:3])
        return dict(a=a, b=b, owners=v[3], geometric_m=v[4], cut_m=v[5], count_a=v[2], count_b=approved['endpoint_count']-v[2])


    def verify_dp(g, c, a, b, chosen, cap=16, objective='cut'):
        states = {0: (0., 0.)}
        for j in range(approved['endpoint_count']):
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
        limit_samples(len(g))
        primary, secondary = (c, g) if objective == 'cut' else (g, c)
        pairs = np.array(list(itertools.combinations_with_replacement(range(len(g)), 2) if duplicates else itertools.combinations(range(len(g)), 2)))
        best = []
        counts = np.arange(approved['endpoint_count']-cap, cap+1)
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
        b1, b2, b3, d, en, living = [rooms[k] for k in [context['wall_reference_213_52'],context['wall_reference_213_57'],context['wall_reference_213_62'],context['wall_reference_213_67'],context['wall_reference_213_71'],context['wall_reference_213_75']]]
        xwall = (b2[1][0]+rooms[context['wall_reference_214_28']][0][0])/2
        north = (b1[2][1]+b2[0][1])/2
        south = (b3[4][1]+en[0][1])/2
        living_n = (d[2][1]+living[0][1])/2
        specs = [
            (context['wall_reference_219_9'],context['wall_reference_219_14'],context['wall_reference_219_36'],[b1[0][0],north],[b2[1][0],north],context['wall_reference_219_87'],False),
            (context['wall_reference_220_9'],context['wall_reference_220_14'],context['wall_reference_220_46'],[xwall,b2[1][1]],[xwall,op[context['wall_reference_220_85']][1]],context['wall_reference_220_96'],False),
            (context['wall_reference_221_9'],context['wall_reference_221_14'],context['wall_reference_221_43'],[b3[0][0],(b2[-1][1]+b3[0][1])/2],[b3[1][0],(b2[-1][1]+b3[0][1])/2],context['wall_reference_221_124'],True),
            (context['wall_reference_222_9'],context['wall_reference_222_14'],context['wall_reference_222_45'],[xwall,d[0][1]],[xwall,b3[4][1]],context['wall_reference_222_90'],False),
            (context['wall_reference_223_9'],context['wall_reference_223_14'],context['wall_reference_223_54'],[en[0][0],south],[b3[4][0],south],context['wall_reference_223_106'],False),
            (context['wall_reference_224_9'],context['wall_reference_224_14'],context['wall_reference_224_43'],[op[context['wall_reference_224_67']][2],living_n],[op[context['wall_reference_224_91']][0],living_n],context['wall_reference_224_111'],False),
            (context['wall_reference_225_9'],context['wall_reference_225_14'],context['wall_reference_225_49'],[op[context['wall_reference_225_75']][2],living_n],[living[1][0],living_n],context['wall_reference_225_119'],False),
        ]
        segments=[]
        for sid,name,wall,start,end,access,closet in specs:
            size=math.dist(start,end); direction=(np.array(end)-start)/size
            lo=(np.array(start)+direction*.2).tolist();hi=(np.array(end)-direction*.2).tolist()
            segments.append(dict(id=sid,name=name,source_wall=wall,source_file=context['wall_reference_231_75'],
                                 raw_start_xz=start,raw_end_xz=end,start_xz=lo,end_xz=hi,length_m=size-.4,
                                 end_clearance_m=.2,access_room=access,existing_wardrobe_context=closet,
                                 buildability='Unverified. 0.20m along-wall end margin is a geometric filter, not clearance certification. No new closet is assumed.'))
        return segments


    def sample_walls(segments, step=.1):
        sites=[];radius=0.
        for s in segments:
            n=math.ceil(s['length_m']/step)
            radius=max(radius,s['length_m']/n/2)
            limit_samples(len(sites)+n+1)
            for i in range(n+1):
                x,z=np.array(s['start_xz'])+(np.array(s['end_xz'])-s['start_xz'])*i/n
                sites.append(dict(id=f"{s['id']}_{i:03}",wall_id=s['id'],x=float(x),y=context['mount_height_m'],z=float(z),access_room=s['access_room']))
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
        for i,j in itertools.combinations(range(approved['candidate_count']),2):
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
                main=assign(g,c,context['baseline_index_a'],context['baseline_index_b'],16-spare,objective)
                reserves.append(dict(min_spare_each=spare,objective=objective,best=public_assignment(v,sites,ends),main_v2_v3=public_assignment(main,sites,ends)))
        heights=[]
        for h in np.round(np.arange(1.,1.801,.1),2):
            gh=g+context['mount_height_m']-h;ch=cuts(gh);best,_=batch_best(gh,ch,keep=1)
            v=assign(gh,ch,context['baseline_index_a'],context['baseline_index_b'])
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
        base_pair=next(q for q in old['pairs'] if q['id']==context['baseline_pair'])
        group_a=np.array([base_pair['endpoint_assignment'][e['id']]==context['baseline_switch_a'] for e in ends])
        fixed_results=[]
        for objective in ['cut','geometry']:
            selected=[]
            for mask in [group_a,~group_a]:
                sumc=fc[:,mask].sum(axis=1);sumg=fg[:,mask].sum(axis=1)
                selected.append(int(np.lexsort((sumg,sumc) if objective=='cut' else (sumc,sumg))[0]))
            ia,ib=selected;owners=np.where(group_a,ia,ib)
            fixed_v=dict(a=ia,b=ib,owners=owners,geometric_m=float(fg[owners,np.arange(approved['endpoint_count'])].sum()),cut_m=int(fc[owners,np.arange(approved['endpoint_count'])].sum()),count_a=approved['baseline_count_a'],count_b=approved['baseline_count_b'])
            fixed_results.append(dict(objective=objective,**public_assignment(fixed_v,fine_sites,ends,fg,fc)))
        height_pairs=[]
        for ha in np.round(np.arange(1.,1.801,.1),2):
            for hb in np.round(np.arange(1.,1.801,.1),2):
                gh=g[context['baseline_indices']].copy();gh[0]+=context['mount_height_m']-ha;gh[1]+=context['mount_height_m']-hb;ch=cuts(gh)
                hv=assign(gh,ch,0,1)
                height_pairs.append(dict(v2_height_m=float(ha),v3_height_m=float(hb),cut_m=hv['cut_m'],geometric_m=hv['geometric_m'],v2_count=hv['count_a'],v3_count=hv['count_b']))
        dense_heights=[]
        for height in [1.,context['mount_height_m'],1.8]:
            hg=fg+context['mount_height_m']-height;hc=cuts(hg);hb,_=batch_best(hg,hc,keep=1)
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
        cells,dx,dz=plane_cells(low,high,step)
        cell_radius=math.hypot(dx,dz)/2
        plane_dist=np.maximum(0,np.linalg.norm(cells[:,None,:]-model.anchors[None,:,:],axis=2)-cell_radius)
        plane_g=plane_dist+vertical_rise(context['attic_height_m'], context['mount_height_m'])+model.fixed
        plane_c=np.ceil(plane_g*1.15+2-1e-10).astype(int)
        plane_lb,npairs=batch_best(plane_g,plane_c,duplicates=True,keep=1)
        plane_geolb,_=batch_best(plane_g,plane_c,objective='geometry',duplicates=True,keep=1)
        garage=[];garage_indices=[j for j,e in enumerate(ends) if e['floor']=='garage']
        for delta in [-3,-1,0,1,3,5,10]:
            shifted=g.copy();shifted[:,garage_indices]+=delta;sc=cuts(shifted)
            bv,_=batch_best(shifted,sc,keep=1);mv=assign(shifted,sc,context['baseline_index_a'],context['baseline_index_b'])
            garage.append(dict(shared_outdoor_delta_m=delta,total_geometry_delta_m=context['garage_count']*delta,total_unrounded_design_delta_m=context['garage_design_multiplier']*delta,
                               main_cut_m=mv['cut_m'],best_cut_m=bv[0]['cut_m'],best_pair=[sites[bv[0]['a']]['id'],sites[bv[0]['b']]['id']]))
        roofmoves=[];oldroof=np.array(model.roof['roof_entry_xz']);nextroof=np.array(model.roof['outdoor_route_xyz'][1]);oldroofleg=math.dist(model.roof['roof_entry_xyz'],nextroof)
        oldrd=model.distances([[s['x'],s['z']] for s in sites],[oldroof])[:,0]
        for dx in [-.4,-.2,0,.2,.4]:
            for dz in [-.4,-.2,0,.2,.4]:
                anchor=oldroof+[dx,dz]
                if not model.poly.covers(Point(anchor)):continue
                nd=model.distances([[s['x'],s['z']] for s in sites],[anchor])[:,0]
                roofdelta=math.dist([anchor[0],context['roof_height_m'],anchor[1]],nextroof)-oldroofleg
                changed=g.copy();changed[:,garage_indices]+=(nd-oldrd+roofdelta)[:,None];nc=cuts(changed)
                bv,_=batch_best(changed,nc,keep=1);mv=assign(changed,nc,context['baseline_index_a'],context['baseline_index_b'])
                roofmoves.append(dict(roof_entry_x=float(anchor[0]),roof_entry_z=float(anchor[1]),main_cut_m=mv['cut_m'],main_geometry_m=mv['geometric_m'],
                                      best_pair=[sites[bv[0]['a']]['id'],sites[bv[0]['b']]['id']],best_cut_m=bv[0]['cut_m']))
        mainpair=next(q for q in old['pairs'] if q['id']==context['baseline_pair'])
        ingress=[]
        for root in [context['baseline_switch_a'],context['baseline_switch_b']]:
            i=next(i for i,s in enumerate(sites) if s['id']==root)
            shedrow=next(q['shed_uplink'] for q in old['pairs'] if q['entry_switch_id']==root)
            sw=next(s for s in mainpair['switches'] if s['id']==root);other=next(s for s in mainpair['switches'] if s['id']!=root)
            ingress.append(dict(entry_switch=root,shed_fiber_geometric_m=shedrow['geometric_m'],shed_fiber_cut_m=shedrow['cut_m'],
                                inter_fiber_cut_m=context['inter_fiber_cut_m'],dc_one_way_m=context['dc_one_way_m'],local_endpoint_count=sw['rj45_used'],transit_endpoint_count=other['rj45_used'],
                                local_ap_ids=sw['ap_ids'],local_camera_ids=sw['camera_ids'],
                                root_switch_failure_shed_disconnected_endpoints=approved['endpoint_count'],second_switch_failure_shed_disconnected_endpoints=other['rj45_used'],
                                second_switch_failure_still_shed_connected_endpoints=sw['rj45_used']))
        result=dict(schema='house-fiber-atlas.deep-route-analysis.v1',source_sha256=hashes,endpoint_count=approved['endpoint_count'],
                    method=dict(distance_engine='Independent corner graph + Floyd-Warshall; visibility at each end; lower garage perimeter measured independently.',
                                allocation='Exact two-bin sorted cost differences with independent dynamic programming checks.',
                                cut_objective='Minimize sum ceil(1.15*full_geometry+2), then total geometry.',
                                physical_status='All sites and roof heights are provisional. Bounds certify this mathematical model only, not buildability or PoE.'),
                    objective_comparison=objectives,reserve_sensitivity=reserves,height_sensitivity=heights,asymmetric_height_sensitivity=height_pairs,wall_segments=segments,
                    dense_wall_search=dict(step_max_m=.1,sites=len(wall_sites),distinct_pairs=n_pairs,height_m=context['mount_height_m'],
                                           winners=[public_assignment(v,wall_sites,ends,wg,wc) for v in wall_best],
                                           geometric_winner=public_assignment(wall_geo[0],wall_sites,ends,wg,wc),
                                           continuous_model_bounds=dict(coverage_radius_m=fine_radius,cut_lower_bound_m=fine_lb[0]['cut_m'],geometric_lower_bound_m=fine_geo_lb[0]['geometric_m'],
                                                                        domain=context['narrative_378_75']),
                                           refined_step_max_m=.01,refined_wall_ids=sorted(winning_walls),refined_site_count=len(fine_sites),
                                           refined_winners=[public_assignment(v,fine_sites,ends,fg,fc) for v in refined],
                                           refined_geometric_winner=public_assignment(refined_geo[0],fine_sites,ends,fg,fc),reserve_sensitivity=wall_reserve,
                                           fixed_baseline_assignment=fixed_results,height_sensitivity=dense_heights),
                    unrestricted_model_lower_bound=dict(height_m=context['mount_height_m'],cell_step_max_m=.5,cell_radius_m=cell_radius,cell_count=len(cells),cell_pair_count=npairs,
                                                          cut_lower_bound_m=plane_lb[0]['cut_m'],geometric_lower_bound_m=plane_geolb[0]['geometric_m'],
                                                          method='Euclidean plane relaxation, rectangular cell cover with radius subtraction, capacity16 each; not a feasible placement or exact continuous optimum.'),
                    garage_sensitivity=garage,roof_entry_sensitivity=roofmoves,ingress_tradeoff=ingress,
                    limitations=[context['narrative_387_29'],
                                 'A low mounting position increases cable length; a high one may impair service access or cooling. Only length is optimized.',
                                 'Power grouping and all unconfirmed loads require a new electrical check after any assignment or feeder-length change.',
                                 'No RF benefit is inferred. No running network or home automation state is read or changed.'])
        # Export full route drawings for the refined cut winner using the independent
        # attic path engine; the unchanged endpoint tail is inherited and validated.
        best=result['dense_wall_search']['refined_winners'][0]
        # Materials are deliberately not summed into a fictitious cross-material cost.
        old_f=mainpair['shed_uplink'];outside_fixed=old_f['geometric_m']-old_f['attic_m']-old_f['house_up_m']
        def materials(plan,height=context['mount_height_m']):
            entries=[]
            for site in plan['sites']:
                attic=float(model.distances([[site['x'],site['z']]],[d['fiber']['exit_xz']])[0,0])
                geo=attic+context['attic_height_m']-height+outside_fixed
                entries.append(dict(site_id=site['id'],shed_route_geometric_m=geo,shed_fiber_cut_m=math.ceil(geo*1.15+6),dc_one_way_m=math.ceil(geo*1.15+2)))
            left,right=plan['sites'];inter=inter_site_length(float(model.distances([[left['x'],left['z']]],[[right['x'],right['z']]])[0,0]), context['attic_height_m'], height)
            root=min(entries,key=lambda x:x['shed_route_geometric_m'])
            return dict(copper_cut_m=plan['cut_m'],shed_entry_site_id=root['site_id'],shed_fiber_cut_m=root['shed_fiber_cut_m'],
                        inter_fiber_geometric_m=inter,inter_fiber_cut_m=math.ceil(inter*1.15+6),independent_dc_feeders=entries,
                        total_dc_one_way_m=sum(e['dc_one_way_m'] for e in entries),assignment_power_status='Not approved. Requires electrical check; no measured load is assumed.')
        for plan in result['dense_wall_search']['refined_winners']+[result['dense_wall_search']['refined_geometric_winner']]+fixed_results:
            plan['materials']=materials(plan)
        for plan in dense_heights:plan['materials']=materials(plan,plan['height_m'])
        for row in heights:
            row['materials']=materials(dict(sites=[dict(sites[i],y=row['height_m']) for i in context['baseline_indices']],cut_m=row['main_cut_m']),row['height_m'])
        result['physical_context']=context['physical_context']
        result['conclusions']=context['conclusions']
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
                route=[[site['x'],site['y'],site['z']]]+[[x,context['attic_height_m'],z] for x,z in attic]+tail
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
        report=f"{context['historical_report_0']}{len(wall_sites)}{context['historical_report_2']}{n_pairs:,}{context['historical_report_4']}{len(fine_sites)}{context['historical_report_6']}{len(fine_sites) * (len(fine_sites) - 1) // 2:,}{context['historical_report_8']}{fine_radius:.6f}{context['historical_report_10']}{fine_lb[0]['cut_m']}{context['historical_report_12']}"
        report=re.sub(r'(?<=[\u0410-\u042f\u0430-\u044f\u0401\u0451])(?=[0-9])|(?<=[0-9])(?=[\u0410-\u042f\u0430-\u044f\u0401\u0451])',' ',report)
        (ROOT/'research/deep-route-analysis.md').write_text(report)
        print(json.dumps(dict(objective_improvements=[x for x in objectives if x['cut_saving_m']],main_height=heights,
                              dense_best={k:v for k,v in best.items() if k not in ['cables','endpoint_assignment']},
                              fixed_assignment=[{k:v for k,v in x.items() if k not in ['cables','endpoint_assignment']} for x in fixed_results],
                              bounds=result['dense_wall_search']['continuous_model_bounds'],plane_bound=result['unrestricted_model_lower_bound']),ensure_ascii=False,indent=2))
    main()


if __name__ == '__main__':
    run('deep_route_analysis', build)
