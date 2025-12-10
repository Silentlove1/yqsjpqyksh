from bs4 import BeautifulSoup
import re
import json
import random
import logging
import requests
from tqdm import tqdm

# 初始化日志对象
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger(__name__)

# 浏览器User-Agent列表
user_agent_list = [
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_3) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/80.0.3987.132 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:73.0) Gecko/20100101 Firefox/73.0',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_3) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/13.0.5 Safari/605.1.15',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36 Edge/16.16299',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/71.0.3578.98 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:63.0) Gecko/20100101 Firefox/63.0',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10.8; rv:21.0) Gecko/20100101 Firefox/21.0',
    'Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:21.0) Gecko/20130331 Firefox/21.0',
    'Mozilla/5.0 (Windows NT 6.2; WOW64; rv:21.0) Gecko/20100101 Firefox/21.0',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_7_2) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/27.0.1453.93 Safari/537.36',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/535.11 (KHTML, like Gecko) Ubuntu/11.10 Chromium/27.0.1453.93 Chrome/27.0.1453.93 Safari/537.36',
    'Mozilla/5.0 (Windows NT 6.2; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/27.0.1453.94 Safari/537.36',
    'Mozilla/5.0 (compatible; WOW64; MSIE 10.0; Windows NT 6.2)'
]


class Crawler:
    def __init__(self):
        self.session = requests.session()

    def run(self):
        self.crawler()

    def response_from_url(self, url):

        while True:
            self.session.headers.update({'User-Agent': random.choice(user_agent_list)})
            try:
                response = self.session.get(url=url)
            except requests.exceptions.ChunkedEncodingError:
                logger.error('获取连接失败', url)
                continue
            break

        return response

    def crawler(self):
        # 获取发送请求, 获取丁香园首页内容
        response = self.response_from_url('https://ncov.dxy.cn/ncovh5/view/pneumonia')
        # 创建BeautifulSoup对象, 解析首页内容
        soup = BeautifulSoup(response.content, 'lxml')
        # 获取首页中最近一日, 世界各国疫情信息
        world_information = re.search(r'\[(.*)\]',
                                       str(soup.find('script', attrs={'id': 'getListByCountryTypeService2true'})))
        # 如果获取到了, 数据, 开始解析数据
        if world_information:
            self. world_parser(world_information)
            logger.info('Successfully crawled')
        else:
            logger.error('no data')

    def world_parser(self, world_information):
        countries = json.loads(world_information.group(0))
        # 写入以json格式最近一日, 世界各国疫情数据
        # with open('../data/country.json', 'w', encoding='utf8') as f:
        #     json.dump(countries, f, ensure_ascii=False)

        datas = []
        for country in tqdm(countries, '采集世界各国疫情数据'):
            res = self.response_from_url(country['statisticsData'])
            statistics_data = res.json()
            data = statistics_data['data']
            for d in data:
                d['countryName'] = country['provinceName']
                d['countryFullName'] = country['countryFullName']
                datas.append(d)
        with open('../data/countries.json', 'w', encoding='utf8') as f:
            json.dump(datas, f, ensure_ascii=False)


if __name__ == '__main__':
    crawler = Crawler()
    crawler.run()
