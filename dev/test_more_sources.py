"""测试更多国内信号源"""
import requests

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
}

def test(name, url, timeout=10):
    try:
        resp = requests.get(url, headers=HEADERS, timeout=timeout, verify=False)
        print(f"{name}: {resp.status_code} ({len(resp.text)} bytes)")
        return resp.status_code == 200 and len(resp.text) > 5000
    except Exception as e:
        print(f"{name}: FAIL - {type(e).__name__}")
        return False

print("测试更多国内源")
print("=" * 40)

# 少数派 - 已确认可用
test("少数派", "https://sspai.com/")

# 36氪 - 试试其他页面
test("36氪首页", "https://36kr.com/")
test("36氪热门", "https://36kr.com/hot-list")
test("36氪资讯", "https://36kr.com/information")

# 知乎 - 试试其他端点
test("知乎首页", "https://www.zhihu.com/")
test("知乎热榜API", "https://www.zhihu.com/api/v3/feed/topstory/hot-lists/total?limit=20")

# CSDN
test("CSDN热榜", "https://blog.csdn.net/nav/news")
test("CSDN首页", "https://www.csdn.net/")

# 简书
test("简书热门", "https://www.jianshu.com/trending")

# 今日头条
test("头条科技", "https://www.toutiao.com/article/list/?tag=news_tech")

# 虎嗅
test("虎嗅", "https://www.huxiu.com/")

# 钛媒体
test("钛媒体", "https://www.tmtpost.com/")

# 水木社区
test("水木社区", "https://www.newsmth.net/nForum/#!mainpage")

# 开源中国
test("开源中国资讯", "https://www.oschina.net/news")

# 博客园
test("博客园", "https://www.cnblogs.com/")

# 掘金 - 试试其他端点
test("掘金首页", "https://juejin.cn/")
test("掘金推荐", "https://juejin.cn/recommended")