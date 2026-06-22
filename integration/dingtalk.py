"""
钉钉集成模块
提供消息通知、审批流对接、通讯录同步等功能
"""
import hashlib
import hmac
import time
from urllib.parse import quote_plus

import requests
from django.conf import settings


class DingTalkClient:
    """钉钉API客户端"""

    BASE_URL = 'https://oapi.dingtalk.com'

    def __init__(self):
        self.app_key = settings.DINGTALK_APP_KEY
        self.app_secret = settings.DINGTALK_APP_SECRET
        self.agent_id = settings.DINGTALK_AGENT_ID
        self._access_token = None

    def get_access_token(self):
        """获取 access_token（带缓存）"""
        if self._access_token:
            return self._access_token
        resp = requests.get(
            f'{self.BASE_URL}/gettoken',
            params={'appkey': self.app_key, 'appsecret': self.app_secret}
        )
        data = resp.json()
        if data.get('errcode') == 0:
            self._access_token = data['access_token']
            return self._access_token
        raise Exception(f'钉钉鉴权失败: {data.get("errmsg")}')

    # ============================================================
    # 工作通知（发送消息给指定用户）
    # ============================================================
    def send_work_notice(self, userid_list, title, content, url=''):
        """发送工作通知"""
        access_token = self.get_access_token()
        body = {
            'agent_id': self.agent_id,
            'userid_list': ','.join(userid_list) if isinstance(userid_list, list) else userid_list,
            'msg': {
                'msgtype': 'markdown',
                'markdown': {
                    'title': title,
                    'text': f'## {title}\n\n{content}\n\n'
                            + (f'[查看详情]({url})' if url else ''),
                },
            },
        }
        resp = requests.post(
            f'{self.BASE_URL}/topapi/message/corpconversation/asyncsend_v2',
            params={'access_token': access_token},
            json=body,
        )
        return resp.json()

    # ============================================================
    # DING 消息（强提醒）
    # ============================================================
    def send_ding(self, userid_list, title, content):
        """发送DING消息（强提醒，适合合同到期/回款逾期等紧急通知）"""
        access_token = self.get_access_token()
        body = {
            'userids': userid_list if isinstance(userid_list, list) else [userid_list],
            'agent_id': self.agent_id,
            'msg': {
                'msgtype': 'text',
                'text': {'content': f'【{title}】{content}'},
            },
        }
        resp = requests.post(
            f'{self.BASE_URL}/topapi/message/corpconversation/asyncsend_v2',
            params={'access_token': access_token},
            json=body,
        )
        return resp.json()

    # ============================================================
    # 通讯录
    # ============================================================
    def get_user_info(self, userid):
        """获取钉钉用户信息"""
        access_token = self.get_access_token()
        resp = requests.get(
            f'{self.BASE_URL}/topapi/v2/user/get',
            params={'access_token': access_token},
            json={'userid': userid},
        )
        return resp.json()

    def get_department_users(self, dept_id):
        """获取部门成员"""
        access_token = self.get_access_token()
        resp = requests.get(
            f'{self.BASE_URL}/topapi/v2/user/list',
            params={'access_token': access_token},
            json={'dept_id': dept_id},
        )
        return resp.json()


# ============================================================
# 业务通知封装
# ============================================================

class CRMNotifier:
    """CRM 业务通知"""

    def __init__(self):
        self.dingtalk = DingTalkClient()

    def new_lead_assigned(self, lead, owner_userid):
        """新线索分配通知"""
        self.dingtalk.send_work_notice(
            userid_list=[owner_userid],
            title='🔔 新线索分配',
            content=f'**线索：**{lead.title}\n'
                    f'**公司：**{lead.company_name or "待确认"}\n'
                    f'**药品类型：**{lead.drug_category or "待确认"}\n'
                    f'**试验分期：**{lead.trial_phase or "待确认"}',
        )

    def quotation_approval_required(self, quotation, approver_userid):
        """报价审批提醒"""
        self.dingtalk.send_work_notice(
            userid_list=[approver_userid],
            title='📋 报价待审批',
            content=f'**报价单号：**{quotation.quotation_no}\n'
                    f'**客户：**{quotation.customer.name}\n'
                    f'**金额：**¥{quotation.final_amount:,.0f}\n'
                    f'**制作人：**{quotation.prepared_by.get_full_name() or quotation.prepared_by.username}',
        )

    def contract_payment_overdue(self, contract, milestone):
        """回款逾期提醒"""
        self.dingtalk.send_ding(
            userid_list=[contract.quotation.prepared_by.username],
            title='⚠️ 回款逾期',
            content=f'合同 {contract.contract_no} 的回款节点「{milestone.name}」'
                    f'已逾期，计划日期：{milestone.planned_date}，'
                    f'金额：¥{milestone.amount:,.0f}',
        )

    def bid_opening_reminder(self, bid):
        """竞标开标提醒"""
        if bid.owner:
            self.dingtalk.send_work_notice(
                userid_list=[bid.owner.username],
                title='📢 竞标开标提醒',
                content=f'**项目：**{bid.title}\n'
                        f'**招标方：**{bid.bidder}\n'
                        f'**开标时间：**{bid.bid_opening_date:%Y-%m-%d %H:%M}',
            )
