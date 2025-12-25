import email.utils
from datetime import datetime
import time


class TimeCalculator:
    @staticmethod
    def parse_rfc822_to_datetime(date_str):
        """将 RSS 标准的 RFC 822 字符串转为 datetime 对象"""
        try:
            if not date_str:
                return None
            utime = email.utils.parsedate_tz(date_str)
            if not utime:
                return None

            timestamp = email.utils.mktime_tz(utime)
            # 统一转为本地时间处理
            return datetime.fromtimestamp(timestamp)
        except Exception:
            return None

    @staticmethod
    def calculate_hours_ago(pub_date_str):
        """计算发布时间距离现在的小时数"""
        pub_dt = TimeCalculator.parse_rfc822_to_datetime(pub_date_str)
        if not pub_dt:
            return 0.0

        now = datetime.now()
        diff = now - pub_dt

        # 计算总秒数并转为小时，保留一位小数
        hours = diff.total_seconds() / 3600
        return round(max(0.0, hours), 1)

    @staticmethod
    def get_now_snapshot():
        """获取当前的快照时间字符串"""
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")