# Downloads the people and their walks from Microsoft Rocketbox (MIT licence) into dl/.
import concurrent.futures as cf, json, os, subprocess, urllib.request
REPO = 'microsoft/Microsoft-Rocketbox'
# The order picks each person's walk and the way they stand, so new people go at the end, in places whose
# walk matches the body they stand in for in resources/people/people.txt.
PEOPLE = """Male_Adult_04 Female_Adult_07 Business_Male_01 Business_Female_02 Male_Adult_07 Female_Adult_09 Business_Male_02 Business_Female_04 Female_Adult_14 Female_Adult_15 Male_Adult_03 Male_Adult_12 Male_Adult_18 Male_Adult_20 Female_Adult_02 Female_Adult_04 Female_Adult_05 Female_Adult_12 Male_Adult_02 Male_Adult_06 Male_Adult_08 Male_Adult_10 Male_Adult_13 Delivery_Male_01
    Female_Adult_06 Female_Adult_11 Female_Adult_13 Female_Adult_17 Male_Adult_05 Male_Adult_09 Male_Adult_11 Male_Adult_17 Business_Female_01 Business_Male_05 Business_Male_07
    Male_Adult_14 Male_Adult_15 Female_Adult_10 Business_Male_03 Construction_Female_01 Business_Female_03 Business_Male_06 Business_Male_04 Male_Adult_19 Police_Male_03 Construction_Male_07 Police_Male_07""".split()
CLIPS = [f'{s}_{c}' for s in 'mf' for c in ('walk_neutral', 'walk_neutral_01', 'walk_neutral_02', 'walk_fast_01', 'cell_phone_textmessage', 'idle_neutral_03', 'idle_neutral_05', 'idle_waiting_01', 'sit_chair_idle_neutral_01', 'sit_chair_idle_neutral_02', 'sit_chair_idle_relaxed_01', 'sit_chair_idle_waiting_01', 'sit_chair_idle_look_around')]
tree = [x['path'] for x in json.load(urllib.request.urlopen(f'https://api.github.com/repos/{REPO}/git/trees/HEAD?recursive=1'))['tree'] if x['type'] == 'blob']
jobs = [(p, f'dl/av/{n}/' + p.split('/')[-1]) for n in PEOPLE for p in tree if p.startswith('Assets/Avatars/') and f'/{n}/' in p and (p.endswith(f'/{n}.fbx') or p.endswith('_color.tga'))]
jobs += [(p, 'dl/anim/' + p.split('/')[-1]) for p in tree if p.split('/')[-1].split('.')[0] in CLIPS and ('motextr_xy/' in p if 'walk' in p else 'motextr_static/' in p)]
def get(j):
    os.makedirs(os.path.dirname(j[1]), exist_ok=True)
    if not os.path.exists(j[1]): subprocess.run(['curl', '-sL', '--fail', '-o', j[1] + '.part', f'https://raw.githubusercontent.com/{REPO}/master/{j[0]}'], check=True); os.rename(j[1] + '.part', j[1])
with cf.ThreadPoolExecutor(10) as ex: list(ex.map(get, jobs))
open('dl/people.txt', 'w').write(' '.join(PEOPLE)); print(len(PEOPLE), 'people,', len(jobs), 'files')
