Write-Host "正在运行GitHub Python项目爬取示例..." -ForegroundColor Green
python main.py --urls https://github.com/python/cpython --max-pages 30 --delay 3 --log-level INFO --format csv
Write-Host "爬取完成！" -ForegroundColor Green