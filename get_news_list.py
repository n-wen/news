import requests
from bs4 import BeautifulSoup
import datetime
import os

# 设置日期格式
current_date = datetime.datetime.now().strftime('%Y-%m-%d')

# 创建hackernews文件夹（如果不存在）
output_folder = 'hackernews'
if not os.path.exists(output_folder):
    os.makedirs(output_folder)

# 定义输出文件路径
output_file = os.path.join(output_folder, f'hackernews-{current_date}.md')

# 获取Hacker News首页内容
url = 'https://news.ycombinator.com/news'
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}
response = requests.get(url, headers=headers)
response.raise_for_status()  # 如果请求失败，抛出异常

soup = BeautifulSoup(response.text, 'html.parser')

# 调试信息：打印页面标题
print(f'页面标题: {soup.title.text}')

# 查找所有新闻条目容器
# Hacker News的新闻条目通常包含在具有特定class的表格行中
news_items = soup.find_all('tr', class_='athing')
print(f'找到 {len(news_items)} 条新闻条目')

# 准备markdown内容
markdown_content = f'# Hacker News 新闻列表 ({current_date})\n\n'

for item in news_items:
    try:
        # 获取排名
        rank_tag = item.find('span', class_='rank')
        rank = rank_tag.text.strip('.') if rank_tag else 'Unknown'
        
        # 获取标题和链接 - 尝试直接查找标题链接
        # 方法1: 查找带有titleline类的span中的a标签
        title_line = item.find('span', class_='titleline')
        if title_line:
            title_a = title_line.find('a')
            if title_a:
                title = title_a.text
                link = title_a['href']
            else:
                title = 'Unknown'
                link = '#'
        else:
            # 方法2: 查找所有a标签并筛选出标题链接
            a_tags = item.find_all('a')
            title = 'Unknown'
            link = '#'
            for a in a_tags:
                # 标题链接通常不会有class，但会有较长的文本
                if not a.has_attr('class') and len(a.text) > 5:
                    title = a.text
                    link = a['href']
                    break
            # 调试信息
            if title == 'Unknown':
                print(f'未找到标题: {str(item)[:300]}')

        # 确保链接是完整的URL
        if not link.startswith('http') and link != '#':
            link = f'https://news.ycombinator.com/{link}'
        
        # 获取子行信息（作者、发布时间、评论数等）
        subtext_tr = item.find_next_sibling('tr')
        author = 'Unknown'
        time = 'Unknown'
        score = '0 points'
        comments = '0 comments'
        
        if subtext_tr:
            subtext_td = subtext_tr.find('td', class_='subtext')
            if subtext_td:
                # 获取作者
                author_tag = subtext_td.find('a', class_='hnuser')
                author = author_tag.text if author_tag else 'Unknown'
                
                # 获取发布时间
                time_tag = subtext_td.find('span', class_='age')
                time = time_tag['title'] if time_tag and 'title' in time_tag.attrs else 'Unknown'
                
                # 获取点赞数
                score_tag = subtext_td.find('span', class_='score')
                score = score_tag.text if score_tag else '0 points'
                
                # 获取评论数
                comment_tags = subtext_td.find_all('a')
                for a in comment_tags:
                    if 'comment' in a.text.lower() or 'discuss' in a.text.lower():
                        comments = a.text
                        break
        
        # 添加到markdown内容
        markdown_content += f'## {rank}. {title}\n'
        markdown_content += f'**链接:** [{link}]({link})\n'
        markdown_content += f'**作者:** {author}\n'
        markdown_content += f'**发布时间:** {time}\n'
        markdown_content += f'**点赞数:** {score}\n'
        markdown_content += f'**评论数:** {comments}\n\n'
        print(f'已处理条目 {rank}: {title}')
    except Exception as e:
        print(f'处理新闻条目时出错: {e}')
        continue

# 保存到文件
with open(output_file, 'w', encoding='utf-8') as f:
    f.write(markdown_content)

print(f'新闻列表已保存到: {output_file}')