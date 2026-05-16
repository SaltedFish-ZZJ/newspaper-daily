"""
报纸连通性测试工具
测试所有7家报纸的抓取能力，同时保留RSS源测试
"""
import sys
import os
import requests
import xml.etree.ElementTree as ET
from datetime import datetime
import time
import threading

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 报纸抓取器（延迟导入，避免依赖问题）
NEWSPAPER_SCRAPERS = {
    "北京日报": "sources.newspapers.beijing.BeijingScraper",
    "中国教育报": "sources.newspapers.jiaoyu.JiaoyuScraper",
    "人民日报电子报": "sources.newspapers.people_epaper.PeopleEpaperScraper",
    "参考消息": "sources.newspapers.cankao.CankaoScraper",
    "南方周末": "sources.newspapers.nanfang.NanfangScraper",
    "中国青年报": "sources.newspapers.zhongqing.ZhongqingScraper",
    "工人日报": "sources.newspapers.workers.WorkersScraper",
}

# RSS源测试配置（保留原有功能）
RSS_SOURCES = {
    # RSSHub本地服务（需手动启动）
    "参考消息-RSSHub": "http://localhost:1200/cankaoxiaoxi",
    "南方周末-推荐": "http://localhost:1200/infzm/1",
    "南方周末-时政": "http://localhost:1200/infzm/2",
    "南方周末-经济": "http://localhost:1200/infzm/3",
    "南方周末-社会": "http://localhost:1200/infzm/4",
    "南方周末-文化": "http://localhost:1200/infzm/5",
}

def test_rsshub_connection():
    """测试RSSHub本地服务是否运行"""
    print("=== 测试 RSSHub 本地服务 ===")
    try:
        resp = requests.get("http://localhost:1200", timeout=5)
        if resp.status_code == 200:
            print("✅ RSSHub 服务正常运行 (端口1200)")
            return True
        else:
            print(f"⚠️ RSSHub 返回状态码: {resp.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ RSSHub 未启动！请先手动启动:")
        print("   cmd窗口执行: cd /d D:\\RSSHub && set NODE_ENV=production && set PORT=1200 && node dist/index.mjs")
        return False
    except Exception as e:
        print(f"❌ 连接RSSHub时出错: {e}")
        return False

def test_rss_source(name, url, timeout=10):
    """测试单个RSS源"""
    try:
        resp = requests.get(url, timeout=timeout, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
        if resp.status_code != 200:
            return {
                'name': name,
                'status': f'HTTP {resp.status_code}',
                'articles': 0,
                'error': True
            }
        
        # 尝试解析XML
        try:
            root = ET.fromstring(resp.text)
            items = root.findall('.//item')
            article_count = len(items)
            
            return {
                'name': name,
                'status': '✅ 正常',
                'articles': article_count,
                'error': False
            }
        except ET.ParseError as e:
            return {
                'name': name,
                'status': f'XML解析错误: {e}',
                'articles': 0,
                'error': True
            }
            
    except requests.exceptions.ConnectionError:
        return {
            'name': name,
            'status': '❌ 连接失败',
            'articles': 0,
            'error': True
        }
    except requests.exceptions.Timeout:
        return {
            'name': name,
            'status': '❌ 超时',
            'articles': 0,
            'error': True
        }
    except Exception as e:
        return {
            'name': name,
            'status': f'❌ 错误: {e}',
            'articles': 0,
            'error': True
        }

def import_scraper(class_path):
    """动态导入报纸抓取器"""
    try:
        module_path, class_name = class_path.rsplit('.', 1)
        module = __import__(module_path, fromlist=[class_name])
        return getattr(module, class_name)
    except Exception as e:
        print(f"导入错误: {e}")
        return None

def test_newspaper(name, class_path):
    """测试单个报纸的抓取能力"""
    try:
        # 动态导入抓取器
        scraper_class = import_scraper(class_path)
        if not scraper_class:
            return {
                'name': name,
                'status': '❌ 导入失败',
                'articles': 0,
                'error': True
            }
        
        # 创建实例
        scraper = scraper_class()
        
        # 设置较短的超时时间用于测试
        original_timeout = None
        try:
            import config
            original_timeout = config.REQUEST_TIMEOUT
            config.REQUEST_TIMEOUT = 10  # 测试用10秒超时
        except:
            pass
        
        # 尝试抓取
        print(f"测试 {name}...", end=' ', flush=True)
        start_time = time.time()
        
        # 使用线程实现超时控制
        result_container = []
        error_container = []
        
        def run_scrape():
            try:
                articles = scraper.scrape()
                result_container.append(articles)
            except Exception as e:
                error_container.append(str(e))
        
        thread = threading.Thread(target=run_scrape)
        thread.daemon = True
        thread.start()
        thread.join(timeout=15)  # 最多等待15秒
        
        if thread.is_alive():
            # 超时
            if original_timeout:
                config.REQUEST_TIMEOUT = original_timeout
            return {
                'name': name,
                'status': '❌ 超时 (>15秒)',
                'articles': 0,
                'error': True
            }
        
        if error_container:
            if original_timeout:
                config.REQUEST_TIMEOUT = original_timeout
            return {
                'name': name,
                'status': f'❌ 抓取错误: {error_container[0][:50]}',
                'articles': 0,
                'error': True
            }
        
        if not result_container:
            if original_timeout:
                config.REQUEST_TIMEOUT = original_timeout
            return {
                'name': name,
                'status': '❌ 无返回结果',
                'articles': 0,
                'error': True
            }
        
        articles = result_container[0]
        elapsed = time.time() - start_time
        
        # 恢复原始超时设置
        if original_timeout:
            config.REQUEST_TIMEOUT = original_timeout
        
        if articles and len(articles) > 0:
            return {
                'name': name,
                'status': f'✅ 正常 ({elapsed:.1f}秒)',
                'articles': len(articles),
                'latest_title': articles[0].title[:30] if articles[0].title else '无标题',
                'error': False
            }
        else:
            return {
                'name': name,
                'status': '⚠️ 无文章返回',
                'articles': 0,
                'error': True
            }
            
    except Exception as e:
        return {
            'name': name,
            'status': f'❌ 异常: {str(e)[:50]}',
            'articles': 0,
            'error': True
        }

def main():
    print("=" * 60)
    print("📰 报纸连通性测试工具")
    print(f"⏰ 测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    # 1. 测试RSSHub连接
    rsshub_running = test_rsshub_connection()
    
    # 2. 测试RSS源（如果RSSHub运行）
    if rsshub_running:
        print("\n=== 测试 RSSHub 源 ===")
        rss_results = []
        for name, url in RSS_SOURCES.items():
            print(f"测试 {name}...", end=' ', flush=True)
            result = test_rss_source(name, url)
            rss_results.append(result)
            if result['error']:
                print(f"❌ {result['status']}")
            else:
                print(f"✅ {result['articles']}篇文章")
            time.sleep(0.5)
        
        # 打印RSS测试结果
        print("\n📊 RSS源测试结果:")
        for r in rss_results:
            icon = "✅" if not r['error'] else "❌"
            print(f"  {icon} {r['name']}: {r['status']}")
    else:
        print("\n⚠️ RSSHub未运行，跳过RSS源测试")
        rss_results = []
    
    # 3. 测试报纸抓取
    print("\n=== 测试报纸抓取连通性 ===")
    newspaper_results = []
    
    for name, class_path in NEWSPAPER_SCRAPERS.items():
        result = test_newspaper(name, class_path)
        newspaper_results.append(result)
        if result['error']:
            print(f"❌ {result['status']}")
        else:
            title_info = f" - {result.get('latest_title', '')}..." if 'latest_title' in result else ""
            print(f"✅ {result['articles']}篇文章{title_info}")
    
    # 4. 打印详细结果
    print("\n" + "=" * 60)
    print("📊 详细结果汇总")
    print("=" * 60)
    
    # 报纸测试结果
    print("\n📰 报纸抓取测试:")
    success_count = 0
    fail_count = 0
    
    for r in newspaper_results:
        icon = "✅" if not r['error'] else "❌"
        print(f"{icon} {r['name']}")
        print(f"   状态: {r['status']}")
        if not r['error']:
            print(f"   文章数: {r['articles']}")
            success_count += 1
        else:
            fail_count += 1
    
    # RSS测试结果
    if rss_results:
        print("\n📡 RSS源测试:")
        for r in rss_results:
            icon = "✅" if not r['error'] else "❌"
            print(f"{icon} {r['name']}")
            print(f"   状态: {r['status']}")
            if not r['error']:
                print(f"   文章数: {r['articles']}")
    
    # 5. 总结
    print("\n" + "=" * 60)
    print("📈 测试总结")
    print("=" * 60)
    print(f"📰 报纸抓取: {success_count}正常, {fail_count}异常")
    print(f"📡 RSS源: {len([r for r in rss_results if not r['error']])}正常")
    
    if rsshub_running:
        print("\n💡 RSSHub 服务正常运行")
        print("   可以运行: python main.py")
    else:
        print("\n💡 需要启动 RSSHub (用于参考消息和南方周末):")
        print("   1. 打开cmd窗口")
        print("   2. 执行: cd /d D:\\RSSHub && set NODE_ENV=production && set PORT=1200 && node dist/index.mjs")
        print("   3. 等待10秒后重新测试")
    
    # 6. 给出建议
    print("\n📋 建议:")
    if fail_count == 0:
        print("  ✅ 所有报纸抓取正常，可以运行 python main.py")
    elif fail_count <= 2:
        print("  ⚠️ 部分报纸抓取失败，可能是网络问题或网站结构变化")
        print("     建议检查失败报纸的网站是否正常访问")
    else:
        print("  ❌ 多数报纸抓取失败，请检查:")
        print("     1. 网络连接是否正常")
        print("     2. 是否需要VPN访问某些网站")
        print("     3. 报纸网站结构是否变化")
    
    # 检查是否需要VPN
    print("\n🌐 网络访问提示:")
    print("  • 北京日报、中国教育报、工人日报: 国内直连")
    print("  • 人民日报电子报: 国内直连")
    print("  • 参考消息、南方周末: 需要RSSHub (本地服务)")
    print("  • 中国青年报: 国内直连")

if __name__ == "__main__":
    main()