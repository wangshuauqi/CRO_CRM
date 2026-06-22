# 种子数据使用说明

## 加载种子数据

```bash
# 所有种子数据（30张表，含客户/商机/报价/模板/品系等）
python manage.py loaddata fixtures/seed_data.json
```

## 重新导出（数据有变动时）

```bash
# 导出全部 CRM 数据
PYTHONIOENCODING=utf-8 python manage.py dumpdata crm --indent 2 > fixtures/seed_data.json
```

## 导出特定表

```bash
# 只导出报价模板数据
python manage.py dumpdata crm.quotetemplate crm.study crm.quotetemplateitem --indent 2 > fixtures/templates.json

# 只导出品系数据
python manage.py dumpdata crm.animalcategory crm.species --indent 2 > fixtures/species.json
```

## 数据内容

当前 seed_data.json 包含：
- 17 个动物品系 + 5 大类
- 15 个药物类型
- 5 个区域
- 8 个法人实体
- 312 个报价模板行 + 77 个 Study + 5 个模板组
- 定价配置和阶梯折扣
- 测试客户/联系人/商机/报价单/活动数据
- 12 个用户账号
