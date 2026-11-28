"""Six historical enclosed-board encounters. All coordinates use the printed orientation."""
from copy import deepcopy
from .ambush import _count, _distance, _unit_ids
from .cachebattle import _flag
from .rounds import d6

# Top-left (column,row) on a grid of two-inch squares. Half-tile offsets are intentional.
# Door entries are (x,y,axis,length); positions are centres in the same coordinates.
# Loose terrain is digitized to the nearest half square. Shading bounds are schematic.
RECT4 = [[0, 0], [6, 0], [0, 6], [6, 6]]
RECT6 = [[x, y] for y in (0, 6) for x in (0, 6, 12)]
CROSS = [[6, 0], [0, 6], [6, 6], [12, 6], [6, 12]]
STAGGER = [[0, 3], [6, 0], [12, 3], [12, 9], [6, 12], [0, 9], [6, 6]]
MAPS = {
    'boxed_1': dict(page=473, tiles=RECT4, zones={'first':[0,0,12,1], 'second':[0,11,12,12]},
        doors=[[3,1.5,'x',2],[5.5,4.5,'x',1],[9,4.5,'x',2],[6.5,10.5,'x',1]],
        barricades=[[1,3.5],[3,4.5],[8,3.5],[10.5,6.5],[3,7.5],[5,8]],
        containers=[[10.5,2],[2.5,8]]),
    'boxed_2': dict(page=474, tiles=CROSS, zones={'attacker':[[6,0,12,3],[0,6,3,12],[15,6,18,12],[6,15,12,18]], 'defender':[6,7.75,12,10.25]},
        doors=[[9,7.5,'x',2],[9,10.5,'x',2],[15,7.5,'x',2]],
        barricades=[[9.5,6],[2.5,7.5],[5.5,7.5],[2,10.5],[14.5,8.5],[8.5,12]],
        containers=[[8.5,14.5],[11.5,6.5]]),
    'boxed_3': dict(page=476, tiles=STAGGER, numbered_tiles={str(i+1):p for i,p in enumerate(STAGGER[:6])},
        zones={}, doors=[[4.5,9.5,'y',1],[4.5,12,'y',2],[6.5,13.5,'x',1],
                        [13.5,12,'y',2],[15,10.5,'x',2]],
        barricades=[[5,6.5],[9,3.5],[11.5,4.5],[12,8.5],[14.5,10],[5.5,12],[12,12],[8,15]],
        containers=[[10.5,7.5]]),
    'boxed_4': dict(page=478, tiles=RECT6, zones={'first':[0,6,6,12], 'second':[12,0,18,6,]},
        arrival_edges=['west','north','north','south','south','east'],
        doors=[[9,4.5,'x',2],[10.5,6,'y',2],[13.5,6.5,'y',1],
               [3,7.5,'x',2],[4.5,9,'y',2]],
        barricades=[[1.5,3],[6,2.5],[12,1.5],[15.5,5],[8.5,6],[6.5,8.5]],
        containers=[[3.5,3.5],[11.5,9.5]]),
    'boxed_5': dict(page=480, tiles=STAGGER, zones={},
        doors=[[4.5,6,'y',2],[10.5,6,'y',2],[3,10.5,'x',2],[6.5,10.5,'x',1],
               [7.5,12,'y',2],[7.5,15,'y',2],[16.5,9.5,'y',1]],
        barricades=[[3.5,7.5],[11.5,8.5],[12.5,9.5],[9,10.5],[5.5,11.5],[12.5,14]],
        containers=[[15.1,5.5],[15.5,6.1],[5.5,8.5]]),
    'boxed_6': dict(page=484, tiles=RECT6, zones={'attacker':[0,0,18,2], 'defender':[0,9,18,12]},
        doors=[[9,4.5,'x',2],[15,4.5,'x',2],[4.5,6,'y',2],[13.5,6.5,'y',1]],
        barricades=[[4.5,2.5],[15,3],[5.5,7],[8,6.5],[10,6.5],[12,8],[7.5,9.5],[10.5,9.5]],
        containers=[]),
}


def layout(*, scenario, feature=None):
    result = deepcopy(MAPS[scenario])
    result.update(cell_inches=2, tile_cells=6, origin='upper_left', y_axis='down')
    if feature is not None:
        if feature not in result:
            raise ValueError('Unknown map feature')
        return {feature: result[feature]}
    return result


def deck(*, general, affiliation, extra=()):
    groups = [_unit_ids(list(group)) for group in (general, affiliation, extra)]
    return {'available':list(dict.fromkeys(item for group in groups for item in group)),
            'private_until_played':True,'other_cards_inactive':True,
            'discard_after_play':True,'discard_unused_at_battle_end':True}


def crew(*, scenario, side, eligible, chosen=None, dice=(), additional_tiles=0, enlarge=False):
    if scenario not in MAPS or side not in ('first','second','attacker','defender'):
        raise ValueError('Identify scenario and side')
    symmetric = scenario in ('boxed_1','boxed_3')
    if symmetric != (side in ('first','second')):
        raise ValueError('Identify the correct side for this encounter')
    pool = _unit_ids(eligible)
    cap = len(pool)
    mode = 'all'
    reserve = False
    minimum = 0
    if scenario=='boxed_1':
        cap = 6 + 2 * _count(additional_tiles) if _flag(enlarge) else 6
        mode, minimum = 'choose', cap
    elif scenario=='boxed_3' or (scenario=='boxed_5' and side=='attacker') or (scenario=='boxed_6' and side=='defender'):
        if len(dice)!=2: raise ValueError('Supply two crew dice')
        n = sum(d6(i) for i in dice)
        cap = 5 + sum(n >= threshold for threshold in (4,6,9,11)) - int(scenario=='boxed_6')
        mode = 'choose'
    elif scenario=='boxed_4':
        if side=='attacker': cap,mode = 6,'choose'
        else:
            if len(dice)!=2: raise ValueError('Supply two crew dice')
            cap,mode,reserve = max(d6(n) for n in dice),'draw',True
            minimum = cap
    elif scenario=='boxed_5' and side=='defender':
        cap,mode,reserve = 5,'choose',True
    if mode=='choose' and chosen is None:
        return {'choose_up_to':min(cap,len(pool)),'required_if_available':min(minimum,len(pool)),
                'keep_private':True}
    members = pool if mode=='all' else pool[:cap] if mode=='draw' else _unit_ids(chosen)
    if not set(members)<=set(pool) or len(members)>cap or len(members)<min(minimum,len(pool)):
        raise ValueError('Ineligible or incorrectly sized crew')
    return {'crew':members,'reserve':[u for u in pool if u not in members] if reserve else [],
            'absent':[u for u in pool if u not in members] if not reserve else [],
            'shortfall_from_required':max(0,minimum-len(members))}


def cards(*, scenario, values):
    if scenario not in MAPS or len(values)!=2: raise ValueError('Supply two values')
    a,b = map(_count,values)
    gaps = [max(0,b-a)//100,max(0,a-b)//100]
    choices={'boxed_1':[2,2],'boxed_2':[2,0],'boxed_3':[1,1],'boxed_4':[2,0],'boxed_5':[3,2],'boxed_6':[2,0]}
    draws=[0,2] if scenario in ('boxed_2','boxed_4','boxed_6') else [0,0]
    bonus_select=gaps if scenario in ('boxed_1','boxed_3') else [0,0]
    if scenario=='boxed_6': draws[1]+=gaps[1]
    return {'choose_up_to':choices[scenario], 'random':draws, 'extra_choose_up_to':bonus_select,
            'extra_choose_or_draw':gaps if scenario=='boxed_2' else [0,0]}


def zone(*, scenario, zone, x, y):
    x,y=map(_distance,(x,y))
    bounds=MAPS[scenario]['zones'][zone]
    rects=bounds if isinstance(bounds[0],list) else [bounds]
    return {'inside':any(l<=x<=r and t<=y<=b for l,t,r,b in rects)}


def deploy(*, scenario):
    order={
        'boxed_1':['rolloff_winner_chooses_zone','alternate_one_from_winner','finish_remaining_units'],
        'boxed_2':['defending_initial_group','full_attacking_crew','remaining_defending_groups'],
        'boxed_3':['rolloff_then_alternate_container_placement','new_rolloff','winner_chooses_empty_numbered_tile','opponent_uses_other_empty_tile'],
        'boxed_4':['defender_chooses_either_zone_and_sets_up','attacker_rolls_objective','attacker_sets_up_other_zone'],
        'boxed_5':['defender_places_objective','defender_reveals_and_sets_up_patrol','attacker_reveals_and_sets_up','attacker_initial_priority'],
        'boxed_6':['defender_prepares_and_places_five_containers','defender_in_lower_zone','attacker_in_upper_zone'],
    }
    return {'steps':order[scenario], 'roles':'rolloff_winner_chooses' if scenario in ('boxed_2','boxed_4','boxed_5','boxed_6') else 'symmetric'}


def ambush(*, stage, group_size=None, selected_centre=False, member_gap=None, die=None,
           inside_zone=False, engaged=False, outside_count=0, roster=None, groups=None):
    if stage=='partition':
        units = _unit_ids(roster)
        if not isinstance(groups,list) or not groups:
            return {'legal':False}
        members = [_unit_ids(group) for group in groups]
        flat = [unit for group in members for unit in group]
        return {'legal':all(len(group)>=2 for group in members) and
                len(flat)==len(set(flat)) and set(flat)==set(units)}
    if stage=='priority':
        return {'priority':'defender' if d6(die)+_count(outside_count)>=7 else 'attacker'}
    if _count(group_size)<2: return {'legal':False}
    if stage=='first':
        return {'legal':_flag(selected_centre) and _distance(member_gap)<=2}
    if stage=='remaining':
        outside_allowed=d6(die)==6
        return {'legal':(outside_allowed and not _flag(engaged)) or (not outside_allowed and _flag(inside_zone)),
                'outside_allowed':outside_allowed}
    raise ValueError('Unknown group placement step')


def points(*, scenario, role, enemy_rank, before_alarm=False):
    if scenario not in MAPS or enemy_rank not in ('commander','deputy','line'):
        raise ValueError('Unknown encounter or opponent rank')
    if role not in ('first','second','attacker','defender'):
        raise ValueError('Unknown scoring side')
    if scenario in ('boxed_1','boxed_2'): score={'commander':3,'deputy':2,'line':1}[enemy_rank]
    elif scenario=='boxed_5': score=int(role=='defender' or (role=='attacker' and _flag(before_alarm)))
    else: score=1
    return {'points':score}


def ending(*, scenario, round_number, at_round_end, on_board, first_failed_round=None,
           failed_side=None, die=None, bonus=None):
    if scenario not in MAPS or len(on_board)!=2 or _count(round_number)<1:
        raise ValueError('Use two board counts and a positive round number')
    counts=list(map(_count,on_board))
    if not _flag(at_round_end):return {'ended':False}
    if 0 in counts:
        if counts==[0,0]: return {'ended':True,'unresolved':'both_empty_bonus_recipient'}
        if bonus is None: return {'ended':True,'request':'remaining_side_bonus_d3','side':int(counts[1]>0)}
        if type(bonus) is not int or not 1<=bonus<=3:raise ValueError('Supply a D3 bonus')
        return {'ended':True,'side':int(counts[1]>0),'points_added':bonus}
    if first_failed_round is None:return {'ended':False}
    if not 1<=_count(first_failed_round)<=round_number or failed_side not in (0,1):
        raise ValueError('Identify the first qualifying cohesion failure')
    if scenario in ('boxed_4','boxed_5','boxed_6') and failed_side!=0:return {'ended':False}
    elapsed=round_number-first_failed_round
    if not elapsed:return {'ended':False}
    if die is None:return {'request':'end_test_d6','modifier':elapsed-1}
    return {'ended':d6(die)+elapsed-1>=4,'modifier':elapsed-1}


def find_site(*, face, occupied_tiles, nearest_other=None, reachable=True):
    tile=d6(face)
    if tile in occupied_tiles:return {'reroll_tile':True}
    return {'tile':tile,'legal':_flag(reachable) and (nearest_other is None or _distance(nearest_other)>=6)}


def loot_deploy(*, tile, occupied_tiles, first_tile=None, within_edge, nearest_enemy=None):
    tile=d6(tile); ids={d6(i) for i in occupied_tiles}
    if len(ids)!=4 or (first_tile is not None and first_tile in ids):
        raise ValueError('Supply the four occupied tiles and any opposing empty tile')
    adjacent= first_tile is not None and ((abs(tile-first_tile)==1) or {tile,first_tile}=={1,6})
    legal=(tile not in ids and tile!=first_tile and _distance(within_edge)<=3 and
           (not adjacent or (nearest_enemy is not None and _distance(nearest_enemy)>6)))
    return {'legal':legal,'adjacent':adjacent}


def loot_points(*, on_start_tile, edge_gap, kind):
    if kind not in ('loot','ammunition'):raise ValueError('Identify container type')
    return {'points':2 if _flag(on_start_tile) and _distance(edge_gap)<=3 and kind=='loot' else 0}


def raid_wave(*, round_number, die, edge_die=None):
    if _count(round_number)<1: raise ValueError('Rounds start at one')
    if d6(die)+round_number<7:return {'arrives':False}
    if edge_die is None:return {'arrives':True,'request':'edge_d6'}
    return {'arrives':True,'edge':MAPS['boxed_4']['arrival_edges'][d6(edge_die)-1],
            'card_short_edge_touches_board':True,'ready_at':'next_priority'}


def raid_entry(*, card_activated, closest_legal, nearest_enemy=None):
    legal=_flag(card_activated) and _flag(closest_legal) and (nearest_enemy is None or _distance(nearest_enemy)>1)
    return {'enter':legal,'actions':2 if legal else 0,'joins_crew':legal}


def raid_objective(*, die, before_cohesion_failure, enemy_rank=None, named_removed=False,
                   cause=None, inflicted_injury=False, action_ended=False, far_short_edge_gap=None):
    face=d6(die)
    if face>3:raise ValueError('Supply a D3')
    if face==1:extra={'commander':2,'deputy':1}.get(enemy_rank,0);depart=False
    elif face==2:extra=(2 if cause in ('contact_attack','finish') else 1) if _flag(named_removed) else 0;depart=False
    else:
        depart=(_flag(inflicted_injury) and _flag(action_ended) and far_short_edge_gap is not None and
                _distance(far_short_edge_gap)<=1)
        extra=int(depart)
    return {'objective':['ranked_removals','secret_target','far_edge'][face-1],
            'depart':depart,'extra_points':extra if _flag(before_cohesion_failure) else 0}


def patrol_deploy(*, kind, edge_gap, seen=False, nearest_ally=None):
    gap=_distance(edge_gap)
    if kind=='objective': return {'legal':gap>8}
    if kind=='sentry': return {'legal':gap>4}
    if kind!='attacker': raise ValueError('Unknown placement kind')
    return {'legal':gap<=4 and not _flag(seen) and nearest_ally is not None and _distance(nearest_ally)<=4}


def patrol_step(*, attacker_die, defender_die, scatter=None, door_gap=None):
    a,b=d6(attacker_die),d6(defender_die)
    if a==b:
        if scatter not in (None,'arrow','hit'):raise ValueError('Unknown direction die')
        return {'move_inches':0,'facing':'request_scatter' if scatter is None else
                'defender_choice' if scatter=='hit' else 'arrow','may_operate_door':False}
    return {'move_inches':min(a,b),'moving_side':'attacker' if a>b else 'defender',
            'facing':'moving_side_choice','may_operate_door':door_gap is not None and _distance(door_gap)<=1}


def patrol_sweep(*, range_dice, observations):
    if len(range_dice)!=2:raise ValueError('Supply a single shared 2D6 distance')
    reach=sum(d6(die) for die in range_dice)
    spotted={}
    for obs in observations:
        observer,unit=obs['observer'],obs['unit']
        gap=_distance(obs['distance'])
        if not _flag(obs['in_arc']) or gap>reach:continue
        cover=obs['cover']
        if cover not in ('open','partial','full'):raise ValueError('Unknown cover')
        threshold=2 if gap<=3 or cover=='open' else 4 if cover=='partial' else 6
        if d6(obs['die'])-int(_flag(obs['prone']))>=threshold:
            spotted.setdefault(observer,[]).append(unit)
    return {'shared_range':reach,'spotted_by':spotted}


def patrol_alert(*, event, pinned=False, engaged=False, alerted=False, reflex_passed=None,
                 attack_strength=0, dice=(), circular=False, round_number=1, attacker_priority_die=None):
    if event=='spot':
        return {'local_alert':True, 'withhold_from_deck':True,'optional_immediate_ranged_attack':reflex_passed,
                'request_reflex_check':reflex_passed is None}
    if event=='action_start':return {'local_alert':_flag(alerted) or _flag(pinned) or _flag(engaged)}
    if event=='serious_injury':return {'local_alert':False}
    if event=='defender_turn_start':return {'alarm':_flag(alerted)}
    if event=='priority':
        return {'alarm':_count(round_number)>=5 and d6(attacker_priority_die)<=2}
    if event=='attacker_ranged_resolved':
        if len(dice)!=2:raise ValueError('Supply two alarm dice')
        return {'alarm':sum(d6(i) for i in dice)+_count(attack_strength)+2*int(_flag(circular))>=10}
    raise ValueError('Unknown patrol alert event')


def patrol_turn(*, event, alarm, shuffled_pool=(), unit=None, local_alert=False, attacker_finished=False):
    if _flag(alarm):return {'use_ordinary_activations':True}
    if event=='priority':return {'grant_ordinary_readiness':False}
    if event=='draw':
        pool=_unit_ids(list(shuffled_pool))
        if not pool:return {'unresolved':'empty_unalerted_patrol_pool'}
        return {'activate':pool[0],'last_patrol_activation_this_phase':_flag(attacker_finished)}
    if event=='finish':return {'return_to_pool':not _flag(local_alert),'unit':unit}
    if event=='attacked':return {'temporarily_withhold':unit,'until':'attack_resolved'}
    raise ValueError('Unknown patrol-deck event')


def patrol_wave(*, alarm, round_start, die=None, shuffled_reserves=(), edge_gap=None, nearest_attacker=None):
    if not (_flag(alarm) and _flag(round_start)):return {'draw':[]}
    pool=_unit_ids(list(shuffled_reserves))
    if not pool:return {'draw':[]}
    count=d6(die)
    result={'draw':pool[:count]}
    if count>len(pool):result['short_deck']=True
    if edge_gap is not None:
        result['location_legal']=_distance(edge_gap)<=1 and (nearest_attacker is None or _distance(nearest_attacker)>12)
    return result


def patrol_objective(*, event, is_defender, alarm=False, required_at_start=False, gap=None, already_disabled=False):
    if event=='card':return {'permitted':not _flag(is_defender) or _flag(alarm) or _flag(required_at_start)}
    if event=='disable':
        legal=not _flag(is_defender) and not _flag(already_disabled) and _distance(gap)<=1
        return {'permitted':legal,'action_slots':2 if legal else 0,'points_added':4 if legal else 0}
    raise ValueError('Unknown objective event')


def cohesion(*, scenario, is_defender):
    if scenario not in MAPS:raise ValueError('Unknown encounter')
    return {'automatic_pass':scenario in ('boxed_4','boxed_5') and _flag(is_defender)}


def sealed(*, event, contents=None, within_zone=False, edge_gap=None, attacker=False,
           already_open=False, kind=None, attack_edge_gap=None, defence_edge_gap=None):
    if event=='prepare':
        if not isinstance(contents,dict) or sorted(contents.values())!=['ammo','ammo','ammo','empty','trap']:
            raise ValueError('Assign three supply, one blank and one trapped blank to five distinct containers')
        return {'legal':_flag(within_zone) and _distance(edge_gap)>=4,'secret':True,'defender_may_reinspect':False}
    if kind not in ('ammo','empty','trap'):raise ValueError('Unknown concealed contents')
    if event=='open':
        if not _flag(attacker) or _flag(already_open):return {'permitted':False}
        return {'permitted':True,'reveal':kind,'immediate_trap':kind=='trap','remove_trap':kind=='trap'}
    if event=='score':
        return {'points':[3*int(kind=='ammo' and _distance(gap)<=6) for gap in (attack_edge_gap,defence_edge_gap)],
                'inspect_unopened':True}
    raise ValueError('Unknown sealed container step')


RULES = {'m.legacy_box_'+key:fn for key,fn in {
    'diagram':layout,'card_deck':deck,'crew':crew,'hands':cards,'zone':zone,'deploy':deploy,
    'ambush_groups':ambush,'casualty_points':points,'ending':ending,'loot_sites':find_site,
    'loot_deploy':loot_deploy,'loot_score':loot_points,'raid_wave':raid_wave,'raid_entry':raid_entry,
    'raid_objective':raid_objective,'patrol_deploy':patrol_deploy,'patrol_step':patrol_step,
    'patrol_sweep':patrol_sweep,'patrol_alert':patrol_alert,'patrol_draw':patrol_turn,
    'patrol_wave':patrol_wave,'patrol_objective':patrol_objective,'defender_cohesion':cohesion,
    'sealed_cache':sealed}.items()}

# Repeated physical tile faces are referenced by a neutral number and the clockwise
# quarter-turn count from their first appearance. This retains the printed tile
# construction independently from any square-centre terrain approximation.
TILE_FACES = {
    'boxed_1':[(1,0),(2,0),(3,0),(4,0)],
    'boxed_2':[(5,0),(6,0),(7,0),(8,0),(9,0)],
    'boxed_3':[(10,0),(3,1),(11,0),(22,0),(8,3),(13,0),(6,1)],
    'boxed_4':[(4,2),(2,0),(14,0),(22,0),(15,0),(8,3)],
    'boxed_5':[(16,0),(10,1),(3,2),(17,0),(1,3),(22,0),(15,2)],
    'boxed_6':[(14,3),(7,3),(16,2),(9,3),(20,0),(21,0)],
}

# For printed terrain features that are integral to a tile, use the graphic as
# a setup witness. Loose rectangles are separately identified in the map.
# A tile face's record refers to its first printed appearance and its own origin
# in the six-square layout, so a physical copy can be oriented without artwork.
for _scenario, _pieces in TILE_FACES.items():
    _map = MAPS[_scenario]
    _map['tile_faces'] = [{'face':face,'clockwise_quarters':rotation}
                          for face,rotation in _pieces]
    _map['approach_to_source_geometry'] = 'schematic_loose_positions_original_fixed_tile_geometry'

# Index digits identify the solid-wall columns at the centres of the six rows of
# the witness tile. Printing, grilles, pools and pit outlines remain separate.
# Straight edges follow square boundaries; use the printed tile for curved edges.
FACE_WALLS = {
    1: ('','014','4','4','4','4'), 2: ('','123','1','4','0145',''),
    3: ('1','1','1','1','12345',''), 4: ('','01234','1','1','1',''),
    5: ('','','','','1234','1'), 6: ('','','','','',''),
    7: ('14','0145','','','0145','14'), 8: ('','014','4','4','4','4'),
    9: ('4','1234','4','4','4',''), 10: ('4','1234','1','1','1234','4'),
    11: ('','12345','','','',''), 13: ('','012345','','','0145','14'),
    14: ('','12345','','','1','1'), 15: ('','4','4','4','12345',''),
    16: ('14','145','1','1','145','14'), 17: ('','12345','','','',''),
    20: ('','','','','',''), 21: ('','12345','','','',''),
    22: ('14','0145','','','0145','14'),
}
# These are observations of integral board features, not grants of additional
# terrain rules. Sites use a local tile coordinate in its displayed orientation.
PRINTED_FEATURES = {
    'boxed_1':[], 'boxed_2':[{'kind':'pit','tile':1},{'kind':'pool','tile':3}],
    'boxed_3':[{'kind':'pool','tile':n} for n in (2,4,5)]+[{'kind':'pit','tile':6}],
    'boxed_4':[{'kind':'pool','tile':5}], 'boxed_5':[],
    'boxed_6':[{'kind':'pool','tile':5}],
}
PASSAGES={
    'boxed_3':[[9.5,1.5,'y'],[1.5,5.5,'x'],[3.5,10.5,'y'],[11.5,13.5,'y']],
    'boxed_4':[[5.5,4.5,'y'],[17.5,7.5,'y']],
    'boxed_5':[[4.5,3.5,'x']],
    'boxed_6':[[0.5,7.5,'y'],[17.5,7.5,'y']],
}
# Undirected axes are rounded to five degrees, clockwise from the printed
# horizontal. An orientation of 155 degrees rises toward the right.
BARRICADE_AXES = {
    'boxed_1': [165, 20, 130, 125, 30, 160],
    'boxed_2': [20, 100, 150, 70, 60, 25],
    'boxed_3': [155, 15, 155, 65, 160, 45, 150, 155],
    'boxed_4': [50, 160, 115, 35, 60, 60],
    'boxed_5': [175, 35, 35, 25, 30, 20],
    'boxed_6': [25, 20, 140, 30, 155, 15, 155, 30],
}
for _scenario, _map in MAPS.items():
    _map['barricade_segments'] = [
        {'centre': list(point), 'clockwise_axis_degrees': angle}
        for point, angle in zip(_map['barricades'], BARRICADE_AXES[_scenario], strict=True)
    ]
    _map['door_controls'] = [[5.1,5.1]] if _scenario == 'boxed_5' else []
    _walls=[]
    for (_x,_y),(_face,_rot) in zip(_map['tiles'],TILE_FACES[_scenario],strict=True):
        for _row,_cols in enumerate(FACE_WALLS[_face]):
            for _col in map(int,_cols):
                _cx,_cy=_col,_row
                for _ in range(_rot):
                    _cx,_cy=5-_cy,_cx
                _walls.append([_x+_cx,_y+_cy])
    _map.update(wall_cells=sorted(_walls), printed_features=PRINTED_FEATURES[_scenario],
                wall_passages=PASSAGES.get(_scenario,[]),
                stationary_hazards=[[2.5,8.5]] if _scenario=='boxed_3' else [])

BRANCHES = {
    'boxed_1':{},
    'boxed_2':{'setup':['ambush_groups'], 'during':['m.ambush_limit']},
    'boxed_3':{'setup':['loot_sites','loot_deploy'], 'during':['m.isolation_event'], 'score':['loot_score']},
    'boxed_4':{'setup':['raid_objective'], 'during':['raid_wave','raid_entry','defender_cohesion'],
               'score':['raid_objective']},
    'boxed_5':{'setup':['patrol_deploy'], 'during':['patrol_draw','patrol_step','patrol_sweep',
           'patrol_alert','patrol_wave','patrol_objective','defender_cohesion'], 'score':['patrol_objective']},
    'boxed_6':{'setup':['sealed_cache'], 'during':['sealed_cache'], 'score':['sealed_cache']},
}


def scenario_rules(*, scenario):
    if scenario not in BRANCHES:
        raise ValueError('Supply a historical boxed encounter key')
    phases={'setup':['diagram','zone','crew','card_deck','hands','deploy'],
            'during':[], 'score':['casualty_points'], 'end':['ending','m.legacy_box_result']}
    for phase,items in BRANCHES[scenario].items():
        phases[phase].extend(items)
    if not MAPS[scenario]['zones']:
        phases['setup'].remove('zone')
    return {phase:[item if item.startswith('m.') else 'm.legacy_box_'+item for item in items]
            for phase,items in phases.items()}


RULES['m.legacy_box_scenario_rules']=scenario_rules
