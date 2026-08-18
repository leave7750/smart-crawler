# 爬虫智能体示例代码

import asyncio
import json
from pathlib import Path
from crawler_agent.core.agent import CrawlerAgent
from crawler_agent.config.config import get_config_for_news, get_config_for_ecommerce, get_default_config
from crawler_agent.monitoring.logging_config import setup_logging


async def basic_crawler_example():
    """基础爬虫示例"""
    print("=== 基础爬虫示例 ===")
    
    # 设置日志
    setup_logging()
    
    # 获取默认配置
    config = get_default_config()
    
    # 设置起始URL
    config['crawler']['start_urls'] = [
        'https://example.com',
        'https://httpbin.org/html',
    ]
    
    # 设置允许的域名
    config['crawler']['allowed_domains'] = [
        'example.com',
        'httpbin.org',
    ]
    
    # 设置最大页面数
    config['crawler']['max_pages'] = 10
    
    # 创建爬虫智能体
    agent = CrawlerAgent(config)
    
    try:
        # 启动爬虫
        await agent.start()
        
        # 等待爬虫完成
        await agent.wait_until_complete()
        
        # 打印统计信息
        agent.print_stats()
        
    except KeyboardInterrupt:
        print("\n用户中断，正在停止爬虫...")
        await agent.stop()
    
    except Exception as e:
        print(f"爬虫运行出错: {e}")
        await agent.stop()


async def news_crawler_example():
    """新闻爬虫示例"""
    print("=== 新闻爬虫示例 ===")
    
    # 设置日志
    setup_logging()
    
    # 获取新闻爬虫配置
    config = get_config_for_news()
    
    # 设置起始URL
    config['crawler']['start_urls'] = [
        'https://news.ycombinator.com',
        'https://www.reuters.com',
    ]
    
    # 设置允许的域名
    config['crawler']['allowed_domains'] = [
        'news.ycombinator.com',
        'reuters.com',
    ]
    
    # 设置最大页面数
    config['crawler']['max_pages'] = 20
    
    # 创建爬虫智能体
    agent = CrawlerAgent(config)
    
    try:
        # 启动爬虫
        await agent.start()
        
        # 等待爬虫完成或超时
        await asyncio.wait_for(agent.wait_until_complete(), timeout=300)  # 5分钟超时
        
        # 打印统计信息
        agent.print_stats()
        
    except asyncio.TimeoutError:
        print("爬虫运行超时，正在停止...")
        await agent.stop()
    
    except KeyboardInterrupt:
        print("\n用户中断，正在停止爬虫...")
        await agent.stop()
    
    except Exception as e:
        print(f"爬虫运行出错: {e}")
        await agent.stop()


async def ecommerce_crawler_example():
    """电商爬虫示例"""
    print("=== 电商爬虫示例 ===")
    
    # 设置日志
    setup_logging()
    
    # 获取电商爬虫配置
    config = get_config_for_ecommerce()
    
    # 设置起始URL
    config['crawler']['start_urls'] = [
        'https://httpbin.org/html',  # 示例页面
    ]
    
    # 设置允许的域名
    config['crawler']['allowed_domains'] = [
        'httpbin.org',
    ]
    
    # 设置最大页面数
    config['crawler']['max_pages'] = 5
    
    # 创建爬虫智能体
    agent = CrawlerAgent(config)
    
    try:
        # 启动爬虫
        await agent.start()
        
        # 等待爬虫完成
        await agent.wait_until_complete()
        
        # 打印统计信息
        agent.print_stats()
        
    except KeyboardInterrupt:
        print("\n用户中断，正在停止爬虫...")
        await agent.stop()
    
    except Exception as e:
        print(f"爬虫运行出错: {e}")
        await agent.stop()


def save_example_config():
    """保存示例配置文件"""
    from crawler_agent.config.config import save_config, get_config_for_news
    
    # 创建配置目录
    config_dir = Path('config')
    config_dir.mkdir(exist_ok=True)
    
    # 保存新闻爬虫配置
    news_config = get_config_for_news()
    save_config(news_config, config_dir / 'news_config.json')
    print(f"新闻爬虫配置已保存到: {config_dir / 'news_config.json'}")
    
    # 保存默认配置
    default_config = get_default_config()
    save_config(default_config, config_dir / 'default_config.json')
    print(f"默认配置已保存到: {config_dir / 'default_config.json'}")


def load_and_run_config():
    """加载配置并运行爬虫"""
    from crawler_agent.config.config import load_config
    
    # 加载配置文件
    config_path = 'config/default_config.json'
    
    if Path(config_path).exists():
        config = load_config(config_path)
        print(f"已加载配置文件: {config_path}")
        
        # 运行爬虫
        asyncio.run(basic_crawler_example())
    else:
        print(f"配置文件不存在: {config_path}")
        print("请先运行 save_example_config() 创建配置文件")


async def custom_crawler_example():
    """自定义爬虫示例"""
    print("=== 自定义爬虫示例 ===")
    
    # 设置日志
    setup_logging()
    
    # 创建自定义配置
    config = get_default_config()
    
    # 自定义并发设置
    config['concurrency']['max_workers'] = 5
    config['concurrency']['delay_range'] = [2, 4]
    
    # 自定义URL管理
    config['url_manager']['max_depth'] = 2
    config['url_manager']['url_blacklist'].extend([
        '.*login.*',
        '.*register.*',
        '.*admin.*',
    ])
    
    # 自定义解析设置
    config['parser_manager']['custom_selectors'] = {
        'title': 'title, h1, .title',
        'content': 'body, main, .content',
        'links': 'a[href]',
    }
    
    # 设置起始URL
    config['crawler']['start_urls'] = [
        'https://example.com',
    ]
    
    # 设置允许的域名
    config['crawler']['allowed_domains'] = [
        'example.com',
    ]
    
    # 设置最大页面数
    config['crawler']['max_pages'] = 15
    
    # 创建爬虫智能体
    agent = CrawlerAgent(config)
    
    try:
        # 启动爬虫
        await agent.start()
        
        # 等待爬虫完成
        await agent.wait_until_complete()
        
        # 获取统计信息
        stats = agent.get_stats()
        
        # 保存统计信息到文件
        with open('crawler_stats.json', 'w', encoding='utf-8') as f:
            json.dump(stats, f, ensure_ascii=False, indent=2)
        
        print(f"统计信息已保存到: crawler_stats.json")
        
    except KeyboardInterrupt:
        print("\n用户中断，正在停止爬虫...")
        await agent.stop()
    
    except Exception as e:
        print(f"爬虫运行出错: {e}")
        await agent.stop()


def main():
    """主函数"""
    import sys
    
    if len(sys.argv) < 2:
        print("使用方法:")
        print("  python examples.py basic      - 运行基础爬虫示例")
        print("  python examples.py news       - 运行新闻爬虫示例")
        print("  python examples.py ecommerce  - 运行电商爬虫示例")
        print("  python examples.py custom     - 运行自定义爬虫示例")
        print("  python examples.py save_config - 保存示例配置文件")
        print("  python examples.py load_config - 加载配置并运行")
        return
    
    command = sys.argv[1]
    
    if command == 'basic':
        asyncio.run(basic_crawler_example())
    
    elif command == 'news':
        asyncio.run(news_crawler_example())
    
    elif command == 'ecommerce':
        asyncio.run(ecommerce_crawler_example())
    
    elif command == 'custom':
        asyncio.run(custom_crawler_example())
    
    elif command == 'save_config':
        save_example_config()
    
    elif command == 'load_config':
        load_and_run_config()
    
    else:
        print(f"未知命令: {command}")
        print("使用 'python examples.py' 查看可用命令")


if __name__ == '__main__':
    main()