"""
解析器管理器 - 负责内容解析和提取
"""

import asyncio
import logging
import re
import json
from typing import Dict, List, Optional, Any
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from crawler_agent.managers.download_manager import DownloadResponse


class ParserManager:
    """解析器管理器类"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        初始化解析器管理器
        
        Args:
            config: 解析配置
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # 提取器配置
        self.extractors = config.get('extractors', [])
        self.link_extraction = config.get('link_extraction', {})
        
        # 内容类型处理器
        self.content_parsers = {
            'text/html': self._parse_html,
            'application/json': self._parse_json,
            'text/xml': self._parse_xml,
            'application/xml': self._parse_xml,
        }
        
        self.logger.info("解析器管理器初始化完成")
    
    async def parse(self, response: DownloadResponse) -> Optional[Dict[str, Any]]:
        """
        解析响应内容
        
        Args:
            response: HTTP响应对象
            
        Returns:
            解析后的数据字典
        """
        try:
            # 获取URL
            url = response.url
            
            # 获取内容类型
            content_type = response.headers.get('Content-Type', '').lower()
            
            # 检查响应状态
            if response.status != 200:
                self.logger.warning(f"响应状态码非200: {url} (状态码: {response.status})")
                return None
            
            # 直接使用已读取的内容
            content = response.text
            
            self.logger.debug(f"解析内容: {url} (类型: {content_type}, 大小: {len(content)} bytes)")
            
            # 根据内容类型选择解析器
            parser_func = None
            for ct, parser in self.content_parsers.items():
                if ct in content_type:
                    parser_func = parser
                    break
            
            # 默认使用HTML解析器
            if parser_func is None:
                parser_func = self._parse_html
            
            # 执行解析
            parsed_data = await parser_func(content, url, content_type)
            
            # 添加元数据
            parsed_data['url'] = url
            parsed_data['content_type'] = content_type
            parsed_data['content_length'] = len(content)
            parsed_data['parse_time'] = asyncio.get_event_loop().time()
            
            return parsed_data
            
        except Exception as e:
            self.logger.error(f"解析失败 {response.url}: {e}")
            return None
    
    async def _parse_html(self, content: str, url: str, content_type: str) -> Dict[str, Any]:
        """解析HTML内容"""
        try:
            # 创建BeautifulSoup对象
            soup = BeautifulSoup(content, 'html.parser')
            
            # 提取基础信息
            data = {
                'title': self._extract_title(soup),
                'content': self._extract_content(soup),
                'metadata': self._extract_metadata(soup),
                'links': self._extract_links(soup, url),
                'images': self._extract_images(soup, url),
                'text': self._extract_text(soup),
                'structured_data': self._extract_structured_data(soup)
            }
            
            # 应用自定义提取器
            for extractor in self.extractors:
                if extractor.get('type') == 'html':
                    custom_data = self._apply_html_extractor(soup, extractor)
                    data.update(custom_data)
            
            return data
            
        except Exception as e:
            self.logger.error(f"HTML解析失败: {e}")
            return {'error': str(e)}
    
    async def _parse_json(self, content: str, url: str, content_type: str) -> Dict[str, Any]:
        """解析JSON内容"""
        try:
            json_data = json.loads(content)
            return {
                'json_data': json_data,
                'data_type': 'json',
                'links': self._extract_links_from_json(json_data, url)
            }
        except json.JSONDecodeError as e:
            self.logger.error(f"JSON解析失败: {e}")
            return {'error': str(e)}
    
    async def _parse_xml(self, content: str, url: str, content_type: str) -> Dict[str, Any]:
        """解析XML内容"""
        try:
            # 使用BeautifulSoup解析XML
            soup = BeautifulSoup(content, 'xml.parser')
            
            return {
                'xml_data': str(soup),
                'data_type': 'xml',
                'links': self._extract_links_from_xml(soup, url)
            }
        except Exception as e:
            self.logger.error(f"XML解析失败: {e}")
            return {'error': str(e)}
    
    def _extract_title(self, soup: BeautifulSoup) -> str:
        """提取标题"""
        # 尝试多个选择器
        title_selectors = ['title', 'h1', 'h2', '.title', '.headline', '#title']
        
        for selector in title_selectors:
            element = soup.select_one(selector)
            if element and element.get_text().strip():
                return element.get_text().strip()
        
        return ""
    
    def _extract_content(self, soup: BeautifulSoup) -> str:
        """提取主要内容"""
        # 移除脚本和样式
        for script in soup(["script", "style"]):
            script.decompose()
        
        # 尝试主要内容选择器
        content_selectors = [
            'main', 'article', '.content', '.main', '#content', '#main',
            '.post-content', '.entry-content', '.article-content'
        ]
        
        for selector in content_selectors:
            content_element = soup.select_one(selector)
            if content_element:
                return content_element.get_text().strip()
        
        # 如果没有找到特定内容区域，返回body文本
        body = soup.find('body')
        if body:
            return body.get_text().strip()
        
        return ""
    
    def _extract_metadata(self, soup: BeautifulSoup) -> Dict[str, str]:
        """提取元数据"""
        metadata = {}
        
        # 提取meta标签
        meta_tags = soup.find_all('meta')
        for tag in meta_tags:
            name = tag.get('name') or tag.get('property') or tag.get('http-equiv')
            content = tag.get('content')
            
            if name and content:
                metadata[name.lower()] = content
        
        # 提取特定meta信息
        important_meta = ['description', 'keywords', 'author', 'robots', 'viewport']
        result = {}
        for key in important_meta:
            if key in metadata:
                result[key] = metadata[key]
        
        return result
    
    def _extract_links(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        """提取页面链接"""
        links = []
        
        # 找到所有a标签
        for link in soup.find_all('a', href=True):
            href = link['href'].strip()
            
            # 跳过空链接和锚点
            if not href or href.startswith('#'):
                continue
            
            # 转换为绝对URL
            absolute_url = urljoin(base_url, href)
            
            # 检查是否允许外部链接
            if not self._is_allowed_link(absolute_url, base_url):
                continue
            
            links.append(absolute_url)
        
        # 去重并保持顺序
        seen = set()
        unique_links = []
        for link in links:
            if link not in seen:
                seen.add(link)
                unique_links.append(link)
        
        return unique_links
    
    def _extract_images(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        """提取图片链接"""
        images = []
        
        for img in soup.find_all('img', src=True):
            src = img['src'].strip()
            if src:
                absolute_url = urljoin(base_url, src)
                images.append(absolute_url)
        
        return images
    
    def _extract_text(self, soup: BeautifulSoup) -> str:
        """提取纯文本内容"""
        # 移除脚本和样式
        for script in soup(["script", "style"]):
            script.decompose()
        
        # 获取文本并清理
        text = soup.get_text()
        
        # 清理空白字符
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = ' '.join(chunk for chunk in chunks if chunk)
        
        return text
    
    def _extract_structured_data(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """提取结构化数据"""
        structured_data = {}
        
        # 提取表格数据
        tables = []
        for table in soup.find_all('table'):
            table_data = self._extract_table_data(table)
            if table_data:
                tables.append(table_data)
        
        if tables:
            structured_data['tables'] = tables
        
        # 提取列表数据
        lists = []
        for list_elem in soup.find_all(['ul', 'ol']):
            list_data = self._extract_list_data(list_elem)
            if list_data:
                lists.append(list_data)
        
        if lists:
            structured_data['lists'] = lists
        
        return structured_data
    
    def _apply_html_extractor(self, soup: BeautifulSoup, extractor: Dict) -> Dict[str, Any]:
        """应用自定义HTML提取器"""
        result = {}
        
        selectors = extractor.get('selectors', {})
        for field, selector in selectors.items():
            try:
                elements = soup.select(selector)
                if elements:
                    # 如果只有一个元素，返回文本；多个元素返回列表
                    if len(elements) == 1:
                        result[field] = elements[0].get_text().strip()
                    else:
                        result[field] = [elem.get_text().strip() for elem in elements]
                else:
                    result[field] = ""
            except Exception as e:
                self.logger.warning(f"选择器提取失败 {field}: {e}")
                result[field] = ""
        
        return result
    
    def _is_allowed_link(self, link_url: str, base_url: str) -> bool:
        """检查链接是否允许"""
        try:
            # 检查是否允许外部链接
            if not self.link_extraction.get('follow_external', False):
                link_domain = urlparse(link_url).netloc
                base_domain = urlparse(base_url).netloc
                
                if link_domain != base_domain:
                    return False
            
            # 检查允许的域名
            allowed_domains = self.link_extraction.get('allowed_domains', [])
            if allowed_domains:
                link_domain = urlparse(link_url).netloc
                if link_domain not in allowed_domains:
                    return False
            
            return True
            
        except Exception:
            return False
    
    def _extract_links_from_json(self, json_data: Any, base_url: str) -> List[str]:
        """从JSON数据中提取链接"""
        links = []
        
        def find_urls(obj):
            if isinstance(obj, str):
                if obj.startswith(('http://', 'https://')):
                    links.append(obj)
            elif isinstance(obj, dict):
                for value in obj.values():
                    find_urls(value)
            elif isinstance(obj, list):
                for item in obj:
                    find_urls(item)
        
        find_urls(json_data)
        return links
    
    def _extract_links_from_xml(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        """从XML数据中提取链接"""
        links = []
        
        # 找到所有可能包含URL的文本
        for element in soup.find_all():
            text = element.get_text().strip()
            if text.startswith(('http://', 'https://')):
                links.append(text)
        
        return links
    
    def _extract_table_data(self, table) -> Optional[Dict[str, Any]]:
        """提取表格数据"""
        try:
            headers = []
            rows = []
            
            # 提取表头
            header_cells = table.find_all('th')
            if header_cells:
                headers = [cell.get_text().strip() for cell in header_cells]
            
            # 提取行数据
            for row in table.find_all('tr'):
                cells = row.find_all(['td', 'th'])
                if cells:
                    row_data = [cell.get_text().strip() for cell in cells]
                    if row_data:
                        rows.append(row_data)
            
            if headers and rows:
                return {
                    'headers': headers,
                    'rows': rows[1:] if len(rows) > 1 else rows  # 跳过表头行
                }
            elif rows:
                return {'rows': rows}
            
            return None
            
        except Exception as e:
            self.logger.warning(f"表格提取失败: {e}")
            return None
    
    def _extract_list_data(self, list_elem) -> Optional[Dict[str, Any]]:
        """提取列表数据"""
        try:
            items = []
            
            for li in list_elem.find_all('li'):
                text = li.get_text().strip()
                if text:
                    items.append(text)
            
            if items:
                return {
                    'type': list_elem.name,  # 'ul' 或 'ol'
                    'items': items
                }
            
            return None
            
        except Exception as e:
            self.logger.warning(f"列表提取失败: {e}")
            return None