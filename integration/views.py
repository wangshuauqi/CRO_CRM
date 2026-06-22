"""钉钉回调等集成视图"""
from rest_framework.response import Response
from rest_framework.views import APIView


class DingTalkCallbackView(APIView):
    """钉钉事件回调接收"""
    permission_classes = []  # 钉钉回调不需要Django认证

    def post(self, request):
        # TODO: 处理钉钉审批回调、消息回调等
        return Response({'errcode': 0, 'errmsg': 'ok'})
