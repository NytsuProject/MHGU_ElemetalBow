from __future__ import annotations
import unittest
import json
from pathlib import Path
import damage_model as dm


def effects(**overrides):
    value={
        'rawFlat':0,'affinity':0,'elementFlat':0,'elementMultiplier':1.0,
        'elementAll':0,'elementSpecific':{},'weaknessExploit':False,
        'criticalElement':False,'criticalBoost':False,'shotUpTrees':set(),
        'loadUp':False,'trueShotUp':False,'challenger':0,
        'peakPerformance':False,'torsoUp':False,'unmodeled':[],'activeNames':[],
    }
    value.update(overrides)
    return value


def weapon(**overrides):
    value={'raw':240,'elemento':'Fuego','elemento_valor':30,'afinidad':0,
           'afinidad_frenesi':None,'power_1':True,'power_2':True,
           'elemento_1':True,'elemento_2':True,'rebalanceClass':'original',
           'powerShotElementMultiplier':1.0,'shotUpElementMultiplier':1.0,
           'carga1_tipo':'Rapid','carga1_nivel':1,'carga2_tipo':'Rapid','carga2_nivel':2,
           'carga3_tipo':'Spread','carga3_nivel':4,'carga4_tipo':'Heavy','carga4_nivel':5}
    value.update(overrides)
    return value


def zone(**overrides):
    value={'id_hitzona':1,'id_monstruo':1,'estado_tabla':'A','nombre_parte_es':'Test zone',
           'disparo':50,'fuego':50,'agua':0,'hielo':0,'trueno':0,'dragon':0,'wex_disparo':1}
    value.update(overrides)
    return value


def attack(**overrides):
    value={'charge':3,'shotType':'Rapid','shotLevel':1,'mvs':[12],
           'powerShot':False,'valorExtra':False,'label':'fixture'}
    value.update(overrides)
    return value


def hit(atk=None,w=None,e=None,z=None,variant='original',coating='none',request=None):
    z=z or zone(); request=request or {'questMultiplier':1.0,'distanceMultiplier':1.5}
    return dm._calc_attack_hits(atk or attack(),w or weapon(),e or effects(),[z['id_hitzona']],
        {z['id_hitzona']:z},request,coating,variant)


class DamageFormulaFixtures(unittest.TestCase):
    def test_motion_values_for_all_shot_patterns(self):
        self.assertEqual(dm.SHOT_MVS['Rapid'][5],[12,4,3,3])
        self.assertEqual(dm.SHOT_MVS['Spread'][5],[5,5,6,5,5])
        self.assertEqual(dm.SHOT_MVS['Pierce'][1],[4,4,4])
        self.assertEqual(dm.SHOT_MVS['Pierce'][5],[4,4,4,4,4])
        self.assertEqual(dm.SHOT_MVS['Heavy'],{1:[11],2:[14],3:[17],4:[19],5:[20]})

    def test_charge_physical_and_elemental_coefficients(self):
        self.assertEqual(dm.CHARGE_RAW,{1:0.4,2:1.0,3:1.5,4:1.7})
        self.assertEqual(dm.CHARGE_ELEMENT,{1:0.7,2:0.85,3:1.0,4:1.125})

    def test_c4_changes_type_only_and_preserves_its_level(self):
        bow=weapon()
        before=dm._shot_record(bow,4,'original')
        after=dm._shot_record(bow,4,'rebalance')
        self.assertEqual((before['shotType'],before['shotLevel']),('Heavy',5))
        self.assertEqual((after['shotType'],after['shotLevel']),('Spread',5))
        self.assertEqual(after['mvs'],dm.SHOT_MVS['Spread'][5])

    def test_power_shot_is_followup_using_next_charge_not_the_c4_record_itself(self):
        seq=dm._sequence(weapon(),3,4,'power','rebalance')
        self.assertEqual([(x['charge'],x['shotType'],x['shotLevel'],x['powerShot']) for x in seq],
                         [(3,'Spread',4,False),(4,'Spread',5,True)])

    def test_raw_element_rounding_fixture_and_separate_hitzones(self):
        # true raw 200: floor(200*1.5*12/100)=36; distance 1.5 -> 54;
        # raw hitzone 50% gives 27. Element: floor(30*1.0)=30; element zone 50%=15.
        r=hit(request={'questMultiplier':1.0,'distanceMultiplier':1.5})
        self.assertEqual(r['raw'],27)
        self.assertEqual(r['element'],15)
        self.assertEqual(r['total'],42)
        # Element is independent of the physical distance multiplier.
        close=hit(request={'questMultiplier':1.0,'distanceMultiplier':1.0})
        self.assertEqual(close['element'],r['element'])
        self.assertEqual(close['raw'],18)

    def test_coatings_are_applied_to_only_their_component(self):
        power=hit(coating='power1')
        element=hit(coating='element2')
        # Power: floor(36*1.35)=48; distance 1.5 ->72; HZ 50%=36.
        self.assertEqual(power['raw'],36)
        self.assertEqual(power['element'],15)
        # Element: floor(30*1.5)=45; elemental HZ 50%=22.5.
        self.assertEqual(element['raw'],27)
        self.assertEqual(element['element'],22.5)
        self.assertEqual(dm._summarize_capacity('power2','rebalance'),50)
        self.assertEqual(dm._summarize_capacity('element2','rebalance'),20)

    def test_true_shot_up_and_valor_extra_are_raw_only(self):
        atk=attack(powerShot=True,charge=3)
        base=hit(atk=atk,w=weapon(),e=effects(),request={'questMultiplier':1.0,'distanceMultiplier':1.0})
        trueshot=hit(atk=atk,w=weapon(),e=effects(trueShotUp=True),request={'questMultiplier':1.0,'distanceMultiplier':1.0})
        valor=hit(atk=attack(powerShot=True,valorExtra=True),w=weapon(),e=effects(),request={'questMultiplier':1.0,'distanceMultiplier':1.0})
        self.assertGreater(trueshot['raw'],base['raw'])
        self.assertEqual(trueshot['element'],base['element'])
        self.assertGreater(valor['raw'],base['raw'])
        self.assertEqual(valor['element'],base['element'])

    def test_critical_boost_and_critical_element_are_separate(self):
        atk=attack(); w=weapon(afinidad=100)
        no_skills=hit(atk,w,effects(),request={'questMultiplier':1.0,'distanceMultiplier':1.0})
        crit_boost=hit(atk,w,effects(criticalBoost=True),request={'questMultiplier':1.0,'distanceMultiplier':1.0})
        crit_element=hit(atk,w,effects(criticalElement=True),request={'questMultiplier':1.0,'distanceMultiplier':1.0})
        self.assertGreater(crit_boost['raw'],no_skills['raw'])
        self.assertEqual(crit_boost['element'],no_skills['element'])
        self.assertGreater(crit_element['element'],no_skills['element'])
        self.assertEqual(crit_element['raw'],no_skills['raw'])

    def test_critical_element_and_hit_zone_order_fixture(self):
        r=hit(w=weapon(afinidad=100),e=effects(criticalElement=True),
              request={'questMultiplier':1.0,'distanceMultiplier':1.0})
        # raw hit 18*1.25=22.5, element 15*1.35=20.25, final hit floor=42.
        self.assertAlmostEqual(r['raw'],22.5)
        self.assertAlmostEqual(r['element'],20.25)
        self.assertEqual(r['total'],42)

    def test_element_skill_plus_global_cap(self):
        e=effects(elementAll=1,elementSpecific={27:2})
        self.assertAlmostEqual(dm._element_from_skills(30,e,'Fuego'),42.0)

    def test_zero_element_raw_heavy_and_negative_affinity(self):
        no_element=hit(w=weapon(elemento='Ninguno',elemento_valor=0))
        self.assertEqual(no_element['element'],0)
        zero=hit(w=weapon(raw=0,elemento='Ninguno',elemento_valor=0))
        self.assertEqual(zero['raw'],0); self.assertEqual(zero['total'],0)
        heavy=hit(atk=attack(shotType='Heavy',shotLevel=5,mvs=[20]),w=weapon(elemento='Ninguno',elemento_valor=0))
        self.assertEqual(heavy['mvs'],[20]); self.assertGreater(heavy['raw'],0)
        negative=hit(w=weapon(afinidad=-100),e=effects(criticalElement=True))
        self.assertEqual(negative['element'],15)
        self.assertLess(negative['total'],hit().get('total'))

    def test_distributed_hitzones_are_taken_per_impact(self):
        zones={1:zone(id_hitzona=1,disparo=80,fuego=10),2:zone(id_hitzona=2,nombre_parte_es='Body',disparo=25,fuego=40)}
        ids=dm._select_zones({'zoneOverrides':{'original:0':[1,2]},'defaultHitzoneId':1},1,'A','original',0,2,zones)
        self.assertEqual(ids,[1,2])

    def test_elemental_coating_depletes_after_twenty_releases(self):
        cats=dm.load_catalogs()
        req={'bowLevelId':368,'monsterId':65,'defaultHitzoneId':240,'state':'A','charge':3,
             'combo':'power','coating':'element2','distanceMultiplier':1.5,'questMultiplier':1.0,'shotsPerTest':60}
        out=dm.simulate(req,cats)
        v=out['rebalance']
        self.assertEqual(v['coatingCapacity'],20)
        seq=v['attacks']; uncoated=[a['uncoatedTotal'] for a in seq]
        coated=[a['total'] for a in seq]
        expected=sum(coated[i%len(coated)] for i in range(20))+sum(uncoated[i%len(uncoated)] for i in range(20,60))
        self.assertEqual(v['testDamage'],round(expected,3))


class RealBuildFixtures(unittest.TestCase):
    def test_paired_builds_are_legal_and_use_equal_jewel_slots(self):
        root=Path(__file__).resolve().parents[1]
        pairs=json.loads((root/'audit_v03'/'equal_slot_builds_verified.json').read_text(encoding='utf-8'))['pairs']
        source=json.loads((root/'audit_v03'/'real_builds_verified.json').read_text(encoding='utf-8'))['profiles']
        by_label={p['label']:p for p in source}
        cat=dm.load_catalogs()
        armor={int(x['id_armadura']):x for x in cat['armor']}
        jewels={int(x['id_joya']):x for x in cat['jewels']}
        for pair in pairs:
            self.assertEqual(pair['elemental']['usedSlotsMatched'],pair['physical']['usedSlotsMatched'])
            self.assertEqual(pair['sharedJewelSlotBudget'],pair['elemental']['usedSlotsMatched'])
            for p in (pair['elemental'],pair['physical']):
                self.assertEqual(len(p['pieces']),5)
                self.assertEqual({x['slot'] for x in p['pieces']},{'Head','Body','Arms','Waist','Legs'})
                self.assertTrue(all(x['recipeRows']>0 for x in p['pieces']))
                base=by_label[p['label']]
                recipe_ids={int(x['id_joya']) for x in base['jewels'] if x['recipeRows']>0}
                placements=p['jewelPlacementsMatched']
                self.assertTrue(all(int(x['jewelId']) in recipe_ids for x in placements))
                armor_ids={ {'Head':'helmet','Body':'chest','Arms':'arms','Waist':'waist','Legs':'legs'}[x['slot']]:x['id'] for x in p['pieces']}
                state=dm._build_state({'bowLevelId':p['bowId'],'armorIds':armor_ids,'jewels':placements},cat)
                self.assertEqual([x['name'] for x in state['activeSkills']],p['activeSkillsMatched'])
                self.assertEqual(sum(int(jewels[int(x['jewelId'])]['ranuras_requeridas']) for x in placements),pair['sharedJewelSlotBudget'])


if __name__=='__main__':
    unittest.main()
