@echo off
echo ========================================
echo 智能爬虫代理系统 - 示例运行脚本合集
echo ========================================
echo.
echo 请选择要运行的示例：
echo 1. GitHub Python项目爬取
echo 2. 百度网页爬取
echo 3. 新闻网站爬取
echo 4. 电商商品爬取
echo 5. 企业官网爬取
echo 6. 自定义URL爬取
echo.
set /p choice="请输入选择(1-6): "

if "%choice%"=="1" goto github
if "%choice%"=="2" goto baidu
if "%choice%"=="3" goto news
if "%choice%"=="4" goto ecommerce
if "%choice%"=="5" goto company
if "%choice%"=="6" goto custom

echo 无效选择！
goto end

:github
echo 正在爬取GitHub Python项目...
python main.py --urls https://github.com/python/cpython --max-pages 30 --delay 3 --log-level INFO --format csv
goto end

:baidu
echo 正在爬取百度网页...
python main.py --urls https://baidu.com --max-pages 10 --delay 2 --log-level DEBUG
goto end

:news
echo 正在爬取新闻网站...
python main.py --urls https://news.sina.com.cn --max-pages 50 --max-depth 2 --delay 1 --log-level INFO --format json --output ./news_data/
goto end

:ecommerce
echo 正在爬取电商商品信息...
python main.py --urls https://item.jd.com/100012043978.html --max-pages 20 --workers 3 --delay 2 --log-level DEBUG
goto end

:company
echo 正在爬取企业官网...
python main.py --urls https://www.apple.com --max-pages 100 --workers 5 --timeout 60 --retries 5 --log-level INFO
goto end

:custom
echo 请输入要爬取的URL：
set /p url="URL: "
echo 请输入最大页面数：
set /p max_pages="最大页面数: "
python main.py --urls %url% --max-pages %max_pages% --log-level DEBUG
goto end

:end
echo.
echo 爬取完成！
echo 数据文件保存在 data/ 目录下
echo 日志文件保存在 logs/ 目录下
pause