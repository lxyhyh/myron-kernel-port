#!/usr/bin/env python3
"""manifest 源码副本的 7.3 API 适配（用 lambda 避免反斜杠转义问题）。"""
import re, sys
p=sys.argv[1]
s=open(p,encoding='utf-8',errors='replace').read()
o=s
s=re.sub(r'dapm->card', lambda m: 'snd_soc_dapm_to_card(dapm)', s)
s=re.sub(r'dapm->dev', lambda m: 'snd_soc_dapm_to_dev(dapm)', s)
s=re.sub(r'dapm->component', lambda m: 'snd_soc_dapm_to_component(dapm)', s)
s=s.replace('snd_soc_dapm_kcontrol_widget(', 'snd_soc_dapm_kcontrol_to_widget(')
s=s.replace('snd_soc_component_get_dapm(', 'snd_soc_component_to_dapm(')
s=s.replace('snd_soc_kcontrol_component(', 'snd_kcontrol_chip(')
s=re.sub(r'iommu_domain_alloc\(([A-Za-z0-9_>.-]+)\.bus\)', lambda m: 'iommu_paging_domain_alloc(&%s)' % m.group(1), s)
s=re.sub(r'pm_qos_add_request\(\s*([^,]+),\s*PM_QOS_CPU_DMA_LATENCY\s*,\s*([^)]+)\)', lambda m: 'cpu_latency_qos_add_request(%s, %s)' % (m.group(1), m.group(2)), s)
s=s.replace('pm_qos_update_request(', 'cpu_latency_qos_update_request(')
s=s.replace('pm_qos_remove_request(', 'cpu_latency_qos_remove_request(')
s=re.sub(r'irq_domain_add_linear\(\s*([^,]+),', lambda m: 'irq_domain_create_linear(of_fwnode_handle(%s),' % m.group(1), s)
s=s.replace('irq_linear_revmap(', 'irq_find_mapping(')
s=re.sub(r'(devm_thermal_of_cooling_device_register\((?:[^;])*?),\s*[^,;]*(?:of_node|node)[^,;]*,', lambda m: m.group(1)+', 0,', s, flags=re.S)
s=s.replace('.remove_new =', '.remove =')
s=s.replace('from_timer(', 'timer_container_of(')
s=re.sub(r'devm_gpio_request\(\s*([^,]+),\s*([^,]+),\s*([^)]+)\)', lambda m: 'devm_gpio_request_one(%s, %s, GPIOF_IN, %s)' % (m.group(1),m.group(2),m.group(3)), s)
    s='\n'.join(l for l in s.splitlines() if 'MODULE_IMPORT_NS(' not in l)
    s=s.replace('strncpy(', 'strscpy(')
if s!=o: open(p,'w',encoding='utf-8').write(s)