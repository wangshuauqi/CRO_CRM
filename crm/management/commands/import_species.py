"""
从「动物品系及项目类型.xlsx」导入三层数据：
  AnimalCategory → Species → SpeciesInventory
  Col 1=存货名称  Col 2=大类  Col 3=饲料单价  Col 4=垫料单价  Col 5=品系  Col 6=备注
"""
import os
from django.core.management.base import BaseCommand
from django.db import transaction
import pandas as pd

EXCEL_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.dirname(__file__))))), '动物品系及项目类型.xlsx')


class Command(BaseCommand):
    help = '从 Excel 导入动物大类/品系/存货名称 + 药物类型'

    def handle(self, *args, **options):
        if not os.path.exists(EXCEL_PATH):
            self.stderr.write(f'Excel not found: {EXCEL_PATH}')
            return

        with transaction.atomic():
            self.import_all()

    def import_all(self):
        from crm.models import AnimalCategory, Species, SpeciesInventory, DrugTypeConfig

        df = pd.read_excel(EXCEL_PATH, sheet_name=0, header=None, skiprows=3)
        # Columns: 0=empty, 1=存货名称, 2=大类, 3=饲料单价, 4=垫料单价, 5=品系, 6=备注

        icons_cat = {'犬': '🐕', '小动物': '🐭', '兔': '🐰', '猴': '🐒', '小型猪': '🐷'}
        icons_sp = {'犬': '🐕', '大鼠': '🐀', 'IVC大鼠': '🐀', '小鼠': '🐭', '仓鼠': '🐹',
                    '豚鼠': '🐹', '兔': '🐰', 'SPF兔': '🐰', '猴': '🐒', '小型猪': '🐷'}

        # Step 1: 大类
        cats = {}
        for cat_name in ['犬', '小动物', '兔', '猴', '小型猪']:
            obj, _ = AnimalCategory.objects.get_or_create(
                name=cat_name,
                defaults={'icon': icons_cat.get(cat_name, '🐭'), 'sort_order': len(cats)}
            )
            cats[cat_name] = obj
        self.stdout.write(f'Created {len(cats)} categories')

        # Step 2: 品系 — 拆分小鼠/仓鼠
        # 从 Excel 的品系列(Col 5)中提取唯一值，处理 "小鼠、仓鼠" 拆分
        raw_strains = set()
        for _, row in df.iterrows():
            s = str(row.iloc[5]).strip() if pd.notna(row.iloc[5]) else ''
            if s and s != 'nan':
                raw_strains.add(s)

        # 拆 "小鼠、仓鼠" → "小鼠" + "仓鼠"
        strain_set = set()
        for s in raw_strains:
            if '、' in s:
                for part in s.split('、'):
                    strain_set.add(part.strip())
            else:
                strain_set.add(s)

        strain_order = ['犬', '大鼠', 'IVC大鼠', '小鼠', '仓鼠', '豚鼠', '兔', 'SPF兔', '猴', '小型猪']
        # 大类→品系映射
        strain_to_cat = {
            '犬': '犬',
            '大鼠': '小动物', 'IVC大鼠': '小动物', '小鼠': '小动物', '仓鼠': '小动物', '豚鼠': '小动物',
            '兔': '兔', 'SPF兔': '兔',
            '猴': '猴',
            '小型猪': '小型猪',
        }

        species_map = {}
        for sn in strain_order:
            if sn in strain_set and sn in strain_to_cat:
                cat = cats[strain_to_cat[sn]]
                obj, _ = Species.objects.get_or_create(
                    category=cat, name=sn,
                    defaults={'icon': icons_sp.get(sn, '🐭'), 'sort_order': len(species_map)}
                )
                species_map[sn] = obj

        self.stdout.write(f'Created {len(species_map)} species')

        # Step 3: 存货名称
        SpeciesInventory.objects.all().delete()
        inv_count = 0
        for _, row in df.iterrows():
            inv_name = str(row.iloc[1]).strip() if pd.notna(row.iloc[1]) else ''
            cat_name = str(row.iloc[2]).strip() if pd.notna(row.iloc[2]) else ''
            feed_price = float(row.iloc[3]) if pd.notna(row.iloc[3]) and row.iloc[3] != 0 else 0
            bed_price = float(row.iloc[4]) if pd.notna(row.iloc[4]) and row.iloc[4] != 0 else 0
            strain_raw = str(row.iloc[5]).strip() if pd.notna(row.iloc[5]) else ''
            remarks = str(row.iloc[6]).strip() if len(row) > 6 and pd.notna(row.iloc[6]) else ''

            if not inv_name or inv_name == 'nan' or inv_name == '无':
                continue
            if not strain_raw or strain_raw == 'nan':
                continue
            if remarks == 'nan':
                remarks = ''

            # 确定品系：如果 strain_raw 含 "小鼠、仓鼠"，根据名称判断
            if '小鼠' in strain_raw and '仓鼠' in strain_raw:
                # 看存货名称里含什么
                if '仓鼠' in inv_name or 'Hamster' in inv_name or '地鼠' in inv_name:
                    strain_name = '仓鼠'
                else:
                    strain_name = '小鼠'
            else:
                strain_name = strain_raw.replace('、', '').strip()

            sp = species_map.get(strain_name)
            if not sp:
                self.stderr.write(f'  Skip {inv_name}: no species for {strain_name}')
                continue

            SpeciesInventory.objects.create(
                species=sp, name=inv_name,
                remarks=remarks,
            )
            inv_count += 1

        self.stdout.write(f'Imported {inv_count} inventory items')

        # Step 4: 药物类型
        df2 = pd.read_excel(EXCEL_PATH, sheet_name=1, header=None, skiprows=3)
        dt_count = 0
        for _, row in df2.iterrows():
            name = str(row.iloc[1]).strip() if len(row) > 1 and pd.notna(row.iloc[1]) else ''
            if not name or name == 'nan':
                continue
            _, created = DrugTypeConfig.objects.get_or_create(
                name=name,
                defaults={'suggested_multiplier': 1.0, 'sort_order': dt_count, 'is_active': True}
            )
            if created:
                dt_count += 1
        self.stdout.write(f'Imported {dt_count} drug types')
