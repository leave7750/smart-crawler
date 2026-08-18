@echo off
echo 正在运行GitHub Python项目爬取示例...
python main.py --urls https://github.com/python/cpython --max-pages 30 --delay 3 --log-level INFO --format csv
echo 爬取完成！
pause