import os
import re
import datetime
import requests
from bs4 import BeautifulSoup
import nltk
from nltk.tokenize import sent_tokenize
from nltk.corpus import stopwords
from collections import Counter

# 确保下载了必要的NLTK资源
nltk.download('punkt_tab', quiet=True)
nltk.download('stopwords', quiet=True)

class NewsSummarizer:
    def __init__(self):
        self.stop_words = set(stopwords.words('english'))
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }

    def load_news_list(self, file_path):
        """加载新闻列表文件"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            return content
        except Exception as e:
            print(f'加载新闻列表文件失败: {e}')
            return None

    def parse_news_list(self, content):
        """解析新闻列表"""
        news_items = []
        # 使用正则表达式匹配新闻条目
        pattern = r'## \d+\. (.+?)\n\*\*链接:\*\* \[(.+?)\]\((.+?)\)'
        matches = re.finditer(pattern, content, re.DOTALL)

        for match in matches:
            title = match.group(1)
            url = match.group(3)
            news_items.append({
                'title': title,
                'url': url
            })

        return news_items

    def fetch_article_content(self, url):
        """获取文章内容"""
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')

            # 尝试提取文章正文
            # 不同网站的HTML结构不同，这里使用通用方法
            # 1. 尝试查找article标签
            article = soup.find('article')
            if article:
                paragraphs = article.find_all('p')
            else:
                # 2. 尝试查找所有p标签
                paragraphs = soup.find_all('p')

            # 提取段落文本
            content = ' '.join([p.get_text(strip=True) for p in paragraphs])
            return content
        except Exception as e:
            print(f'获取文章内容失败 ({url}): {e}')
            return ''

    def generate_summary(self, content, num_sentences=3):
        """生成文章摘要"""
        if not content:
            return '无法获取文章内容'

        # 分句
        sentences = sent_tokenize(content)

        # 如果句子数量不足，返回所有句子
        if len(sentences) <= num_sentences:
            return ' '.join(sentences)

        # 简单的TF-IDF摘要算法
        # 1. 计算词频
        words = ' '.join(sentences).lower().split()
        words = [word for word in words if word.isalpha() and word not in self.stop_words]
        word_freq = Counter(words)

        # 2. 计算句子分数
        sentence_scores = {}
        for i, sentence in enumerate(sentences):
            sentence_words = sentence.lower().split()
            sentence_words = [word for word in sentence_words if word.isalpha() and word not in self.stop_words]
            score = sum(word_freq[word] for word in sentence_words)
            sentence_scores[i] = score

        # 3. 选择分数最高的句子
        top_sentences = sorted(sentence_scores.items(), key=lambda x: x[1], reverse=True)[:num_sentences]
        top_sentences.sort(key=lambda x: x[0])  # 按原顺序排序

        # 4. 生成摘要
        summary = ' '.join([sentences[i] for i, _ in top_sentences])
        return summary

    def create_directory(self, date, title):
        """创建目录结构"""
        # 清理标题，用于文件名
        clean_title = re.sub(r'[<>:"\\/?*|]', '_', title)
        
        # 创建日期目录
        date_dir = os.path.join('hackernews', date)
        os.makedirs(date_dir, exist_ok=True)
        
        # 返回完整的文件路径
        return os.path.join(date_dir, f'{clean_title}.md')

    def run(self):
        """运行新闻摘要生成流程"""
        # 获取今日日期
        today = datetime.date.today().strftime('%Y-%m-%d')
        news_file = os.path.join('hackernews', f'hackernews-{today}.md')
        
        # 检查新闻文件是否存在
        if not os.path.exists(news_file):
            print(f'新闻文件 {news_file} 不存在')
            return
        
        # 加载新闻列表
        print(f'加载新闻列表: {news_file}')
        content = self.load_news_list(news_file)
        if not content:
            return
        
        # 解析新闻列表
        news_items = self.parse_news_list(content)
        print(f'找到 {len(news_items)} 条新闻')
        
        # 为每条新闻生成摘要
        for i, item in enumerate(news_items, 1):
            title = item['title']
            url = item['url']
            print(f'处理新闻 {i}/{len(news_items)}: {title}')
            
            # 获取文章内容
            content = self.fetch_article_content(url)
            if not content:
                print(f'  无法获取内容，跳过')
                continue
            
            # 创建目录并保存原始内容
            file_path = self.create_directory(today, title)
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(f'# {title}\n\n')
                f.write(f'**原始链接:** [{url}]({url})\n\n')
                f.write(f'## 原始内容\n\n')
                if content:
                    f.write(f'{content}\n')
                else:
                    f.write('无法获取文章内容\n')
            
            print(f'  原始内容已保存: {file_path}')
        
        print('所有新闻原始内容保存完成!')

# 运行脚本
if __name__ == '__main__':
    summarizer = NewsSummarizer()
    summarizer.run()