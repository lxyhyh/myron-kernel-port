#!/usr/bin/env python3
"""manifest 源码副本的 7.3 API 适配。"""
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
# 7.3: iommu_domain_alloc(bus) 改为 iommu_paging_domain_alloc(dev)
s=re.sub(r'iommu_domain_alloc\(([A-Za-z0-9_>.-]+)\.bus\)', r'iommu_paging_domain_alloc(&\1)', s)
# 7.3: devm_thermal_of_cooling_device_register(dev, u32 id, type, data, ops)，去掉 of_node 参数
s=re.sub(r'(devm_thermal_of_cooling_device_register\((?:[^;])*?),\s*[^,;]*(?:of_node|node)[^,;]*,', r'\1, 0,', s, flags=re.S)
if s!=o: open(p,'w',encoding='utf-8').write(s)
