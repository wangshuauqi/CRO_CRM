#!/usr/bin/env python3
"""按商务部组织架构创建账号和权限"""
import os, sys, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
django.setup()
from django.contrib.auth.models import User
from crm.models import *

# 1. 管理员和跨区域角色 = superuser（看全部数据）
superuser_list = ['admin', 'lixiuxiu', 'haoqiang', 'wangjiao',
                  'xuhui', 'songxiaoting', 'caogongyu', 'liyanan']
for u in User.objects.filter(username__in=superuser_list):
    u.is_superuser = True
    u.is_staff = True
    u.save(update_fields=['is_superuser', 'is_staff'])
    print(f'  SUPERUSER: {u.first_name or u.username}')

# 2. 区域BD — 只看自己区域
bd_region_map = {
    'bd_huabei': '华北',
    'bd_huadong': '华东',
    'bd_huazhong': '华中',
    'bd_xinan': '西南',
}

for username, region_name in bd_region_map.items():
    user = User.objects.get(username=username)
    user.is_superuser = False
    user.is_staff = True
    user.save(update_fields=['is_superuser', 'is_staff'])
    region = Region.objects.get(name=region_name)
    UserProfile.objects.update_or_create(user=user, defaults={'region': region})
    print(f'  BD: {user.first_name} -> {region_name}')

# 3. 给各区域BD分配客户
admin_user = User.objects.get(username='admin')
client_map = {
    'bd_huabei': ['恒瑞医药', '石药集团'],
    'bd_huadong': ['华大基因', '复星医药', '君实生物'],
    'bd_huazhong': ['齐鲁制药'],
    'bd_xinan': ['康希诺'],
}
for username, names in client_map.items():
    user = User.objects.get(username=username)
    for name in names:
        acct = Account.objects.filter(name__icontains=name).first()
        if acct:
            acct.bd_owner = user
            acct.save(update_fields=['bd_owner'])
            Opportunity.objects.filter(account=acct).update(bd_owner=user)
    print(f'  {user.first_name}: {len(names)} clients assigned')

print()
print('=== 登录信息 ===')
print('admin        / admin123  开发管理员')
print('lixiuxiu     / saife123  李秀秀 商务总经理')
print('haoqiang     / saife123  郝强 商务副总经理')
print('wangjiao     / saife123  王姣 商务助理')
print('xuhui        / saife123  徐慧 报价组')
print('songxiaoting / saife123  宋晓婷 报价组')
print('caogongyu    / saife123  曹攻宇 报价组')
print('liyanan      / saife123  李雅楠 报价组')
print('bd_huabei    / saife123  华北BD（只看华北）')
print('bd_huadong   / saife123  华东BD（只看华东）')
print('bd_huazhong  / saife123  华中BD（只看华中）')
print('bd_xinan     / saife123  西南BD（只看西南）')
