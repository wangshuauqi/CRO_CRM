"""
AI 服务层 — 统一调用 DeepSeek API
三个智能体：客户洞察 / 周报总结 / 分析专家
"""
import json
import os
from openai import OpenAI

# 从环境变量读取 DeepSeek 配置
_client = None


def _get_client():
    global _client
    if _client is None:
        import httpx
        http_client = httpx.Client(proxy=None, trust_env=False)
        _client = OpenAI(
            api_key=os.getenv('OPENAI_API_KEY', ''),
            base_url=os.getenv('OPENAI_BASE_URL', 'https://api.deepseek.com/v1'),
            http_client=http_client,
        )
    return _client


def _call_ai(system_prompt, user_prompt, model=None, temperature=0.3):
    """通用 AI 调用"""
    try:
        client = _get_client()
        response = client.chat.completions.create(
            model=model or os.getenv('OPENAI_MODEL', 'deepseek-chat'),
            messages=[
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': user_prompt},
            ],
            temperature=temperature,
            max_tokens=2000,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f'[AI服务暂时不可用: {e}]'


# ══════════════════════════════════════════════
# 1. AI 客户洞察 — 拜访前简报
# ══════════════════════════════════════════════

def generate_account_brief(account_data):
    """根据客户数据生成拜访前简报"""
    prompt = f"""你是赛赋医药CRO公司的商务智能助手。请根据以下客户数据，生成一份简洁的"拜访前简报"，帮助BD在拜访前快速了解客户。

客户信息：
- 公司名称：{account_data.get('name', '未知')}
- 企业类型：{account_data.get('account_type', '未知')}
- 客户分级：{account_data.get('tier', '未知')}
- 合作状态：{account_data.get('status', '未知')}
- 研发管线规模：{account_data.get('pipeline_scale', '未知')}
- 主要治疗领域：{account_data.get('therapeutic_areas', '未知')}
- 药物类型偏好：{account_data.get('drug_modality', '未知')}
- 累计合同额：{account_data.get('total_contract_value', '0')}万元
- 进行中项目数：{account_data.get('active_projects', '0')}
- 最近活动：{account_data.get('last_activity', '无')}
- 活跃商机：{account_data.get('opportunities', '无')}
- 联系人：{account_data.get('contacts', '无')}
- 竞争情报：{account_data.get('competitors', '无')}
- 最近邮件：{account_data.get('recent_emails', '无')}

请用中文生成，格式如下（用 Markdown）：

## 📊 {account_data.get('name', '')} 拜访简报

**基本信息**：（一句话概括企业规模、管线、领域）

**🗣 关键联系人**：（列出关键决策人及角色）

**💰 合作历史**：（合同金额、项目数、最近合作）

**🔥 当前商机**：（活跃商机概述和预估金额）

**🏃 最近动态**：（近期BD活动和邮件往来摘要）

**⚔️ 竞争态势**：（已知竞争对手和我方优势）

**💡 建议策略**：（2-3条具体的拜访建议）

保持简洁，每部分1-2句话。总共不超过300字。"""

    return _call_ai('你是CRO商务智能助手，输出简洁专业的客户分析。', prompt)


# ══════════════════════════════════════════════
# 2. AI 周报总结
# ══════════════════════════════════════════════

def generate_weekly_summary(weekly_data):
    """根据统计数据生成周报文字总结"""
    prompt = f"""请根据以下赛赋医药CRO公司BD团队的周报数据，生成一段简洁的周报总结。

本周数据：
- 统计周期：{weekly_data.get('week', '未知')}
- 团队总活动数：{weekly_data.get('total_activities', 0)}
- 新增商机：{weekly_data.get('new_opportunities', 0)}
- 本周赢单：{weekly_data.get('won_opportunities', 0)}
- 高危商机（>14天未跟进）：{weekly_data.get('at_risk', 0)}
- 停滞商机（7-14天未跟进）：{weekly_data.get('stalled', 0)}
- 新建报价：{weekly_data.get('new_quotes', 0)}
- 每人数据：{json.dumps(weekly_data.get('by_user', []), ensure_ascii=False)}

请生成（用 Markdown）：

## 📊 本周总结

**关键数字**：（1句话概括核心数据）

**✅ 亮点**：（2-3条本周做得好的）

**⚠️ 需关注**：（需要跟进的预警项）

**📅 下周重点**：（2-3条建议）

总共不超过200字。"""

    return _call_ai('你是CRO BD团队的周报助手，输出简洁有力的周报总结。', prompt)


# ══════════════════════════════════════════════
# 3. AI 分析专家 — 自然语言查数据
# ══════════════════════════════════════════════

def analyze_query(question, context_data):
    """自然语言查询分析"""
    prompt = f"""你是赛赋医药CRO CRM系统的数据分析专家。用户用自然语言提问，你需要根据提供的数据回答。

当前系统数据概览：
{json.dumps(context_data, ensure_ascii=False, default=str)}

用户问题：{question}

请用中文简洁回答（不超过150字）。如果数据不足以回答，说明缺少什么数据。"""

    return _call_ai('你是CRO CRM数据分析专家，用数据说话，回答简洁准确。', prompt, temperature=0.2)
