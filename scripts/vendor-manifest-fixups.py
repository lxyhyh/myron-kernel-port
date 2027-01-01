#!/usr/bin/env python3
"""对 manifest 编译用的源码副本做 7.3 API 适配（仅机械改名，不改逻辑）。"""
import re, sys
p=sys.argv[1]
s=open(p,encoding='utf-8',errors='replace').read()
o=s
s=re.sub(r'\bdapm->card\b', 'snd_soc_dapm_to_card(dapm)', s)
s=re.sub(r'\bdapm->dev\b', 'snd_soc_dapm_to_dev(dapm)', s)
s=re.sub(r'\bdapm->component\b', 'snd_soc_dapm_to_component(dapm)', s)
s=s.replace('snd_soc_dapm_kcontrol_widget(', 'snd_soc_dapm_kcontrol_to_widget(')
s=s.replace('snd_soc_component_get_dapm(', 'snd_soc_component_to_dapm(')
s=s.replace('snd_soc_kcontrol_component(', 'snd_kcontrol_chip(')
if s!=o: open(p,'w',encoding='utf-8').write(s)
