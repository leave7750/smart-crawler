@echo off
echo ========================================
echo 智能爬虫代理系统 - 快速开始
echo ========================================
echo.
echo 正在运行GitHub Python项目爬取示例...
echo 命令：python main.py --urls https://github.com/python/cpython --max-pages 30 --delay 3 --log-level INFO --format csv
echo.
python main.py --urls https://github.com/python/cpython --max-pages 30 --delay 3 --log-level INFO --format csv
echo.
echo ========================================
echo 爬取完成！
echo ========================================
echo 数据文件位置：data/ 目录下
echo 日志文件位置：logs/ 目录下
echo.
pause