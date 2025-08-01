import re
import os
import datetime
import matplotlib.pyplot as plt
from collections import Counter
from urllib.parse import urlparse
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from wordcloud import WordCloud

# 下载必要的NLTK数据
nltk.download('punkt', quiet=True)
nltk.download('stopwords', quiet=True)

class NewsAnalyzer:
    def __init__(self):
        self.stop_words = set(stopwords.words('english'))
        # 添加额外的停用词
        self.stop_words.update(['hn', 'ycombinator', 'hacker', 'news', 'https', 'http', 'www'])
        
    def load_news_file(self, file_path):
        """加载新闻markdown文件"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            return content
        except Exception as e:
            print(f'加载文件失败: {e}')
            return None

    def parse_news_content(self, content):
        """解析新闻内容"""
        news_items = []
        # 使用正则表达式匹配新闻条目
        pattern = r'## \d+\. (.+?)\n\*\*链接:\*\* \[(.+?)\]\((.+?)\)\n\*\*作者:\*\* (.+?)\n\*\*发布时间:\*\* (.+?) \d+\n\*\*点赞数:\*\* (.+?)\n\*\*评论数:\*\* (.+?)\n'
        matches = re.finditer(pattern, content, re.DOTALL)

        for match in matches:
            title = match.group(1)
            link_text = match.group(2)
            url = match.group(3)
            author = match.group(4)
            publish_time = match.group(5)
            score = match.group(6)
            comments = match.group(7)

            # 解析域名
            domain = urlparse(url).netloc
            if domain.startswith('www.'):
                domain = domain[4:]

            # 解析点赞数
            score_num = 0
            try:
                score_num = int(re.search(r'(\d+)', score).group(1))
            except:
                pass

            # 解析评论数
            comments_num = 0
            try:
                if 'discuss' in comments.lower():
                    comments_num = 0
                else:
                    comments_num = int(re.search(r'(\d+)', comments).group(1))
            except:
                pass

            news_items.append({
                'title': title,
                'url': url,
                'domain': domain,
                'author': author,
                'publish_time': publish_time,
                'score': score_num,
                'comments': comments_num
            })

        return news_items

    def extract_keywords(self, news_items):
        """提取关键词"""
        all_title_words = []

        for item in news_items:
            # 分词
            words = word_tokenize(item['title'].lower())
            # 过滤停用词和非字母词
            words = [word for word in words if word.isalpha() and word not in self.stop_words]
            all_title_words.extend(words)

        return Counter(all_title_words)

    def generate_word_cloud(self, keywords, output_file='word_cloud.png'):
        """生成词云"""
        wordcloud = WordCloud(width=800, height=400, background_color='white').generate_from_frequencies(keywords)
        plt.figure(figsize=(10, 5))
        plt.imshow(wordcloud, interpolation='bilinear')
        plt.axis('off')
        plt.savefig(output_file)
        print(f'词云已保存到: {output_file}')

    def analyze_domain_distribution(self, news_items):
        """分析域名分布"""
        domains = [item['domain'] for item in news_items]
        domain_counts = Counter(domains)
        return domain_counts

    def visualize_domain_distribution(self, domain_counts, output_file='domain_distribution.png'):
        """可视化域名分布"""
        # 获取前10个最常见的域名
        top_domains = domain_counts.most_common(10)
        domains, counts = zip(*top_domains)

        plt.figure(figsize=(12, 6))
        plt.bar(domains, counts)
        plt.title('新闻来源域名分布 (Top 10)')
        plt.xlabel('域名')
        plt.ylabel('数量')
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        plt.savefig(output_file)
        print(f'域名分布图已保存到: {output_file}')

    def analyze_score_comments(self, news_items):
        """分析点赞数和评论数的关系"""
        scores = [item['score'] for item in news_items]
        comments = [item['comments'] for item in news_items]

        plt.figure(figsize=(10, 6))
        plt.scatter(scores, comments, alpha=0.5)
        plt.title('点赞数与评论数关系')
        plt.xlabel('点赞数')
        plt.ylabel('评论数')
        plt.savefig('score_comments_relation.png')
        print('点赞数与评论数关系图已保存到: score_comments_relation.png')

    def generate_report(self, news_items, keywords, domain_counts):
        """生成分析报告"""
        report = []
        report.append('# Hacker News 新闻分析报告')
        report.append(f'分析日期: {datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
        report.append(f'分析新闻数量: {len(news_items)}')
        report.append('\n## 基本统计')
        report.append(f'- 平均点赞数: {sum(item["score"] for item in news_items) / len(news_items):.2f}')
        report.append(f'- 平均评论数: {sum(item["comments"] for item in news_items) / len(news_items):.2f}')
        report.append(f'- 点赞数最高的新闻: {max(news_items, key=lambda x: x["score"])["title"]} (点赞数: {max(news_items, key=lambda x: x["score"])["score"]})')
        report.append(f'- 评论数最多的新闻: {max(news_items, key=lambda x: x["comments"])["title"]} (评论数: {max(news_items, key=lambda x: x["comments"])["comments"]})')

        report.append('\n## 关键词分析')
        report.append('出现频率最高的20个关键词:')
        for word, count in keywords.most_common(20):
            report.append(f'- {word}: {count} 次')

        report.append('\n## 域名分布')
        report.append('新闻来源Top 10域名:')
        for domain, count in domain_counts.most_common(10):
            report.append(f'- {domain}: {count} 篇')

        # 保存报告
        with open('news_analysis_report.md', 'w', encoding='utf-8') as f:
            f.write('\n'.join(report))
        print('分析报告已保存到: news_analysis_report.md')

    def run_analysis(self, file_path):
        """运行完整分析流程"""
        print(f'开始分析新闻文件: {file_path}')
        content = self.load_news_file(file_path)
        if not content:
            return

        news_items = self.parse_news_content(content)
        if not news_items:
            print('未找到新闻条目')
            return

        print(f'成功解析 {len(news_items)} 条新闻')

        # 提取关键词
        keywords = self.extract_keywords(news_items)

        # 生成词云
        self.generate_word_cloud(keywords)

        # 分析域名分布
        domain_counts = self.analyze_domain_distribution(news_items)

        # 可视化域名分布
        self.visualize_domain_distribution(domain_counts)

        # 分析点赞数和评论数关系
        self.analyze_score_comments(news_items)

        # 生成报告
        self.generate_report(news_items, keywords, domain_counts)

        print('分析完成！')

if __name__ == '__main__':
    # 获取最新的新闻文件
    output_folder = 'hackernews'
    current_date = datetime.datetime.now().strftime('%Y-%m-%d')
    news_file = os.path.join(output_folder, f'hackernews-{current_date}.md')

    # 如果当天的新闻文件不存在，使用最新的文件
    if not os.path.exists(news_file):
        print(f'未找到当天的新闻文件: {news_file}')
        # 查找最新的文件
        files = [f for f in os.listdir(output_folder) if f.startswith('hackernews-') and f.endswith('.md')]
        if files:
            files.sort(reverse=True)
            news_file = os.path.join(output_folder, files[0])
            print(f'使用最新的新闻文件: {news_file}')
        else:
            print('未找到任何新闻文件')
            exit(1)

    analyzer = NewsAnalyzer()
    analyzer.run_analysis(news_file)