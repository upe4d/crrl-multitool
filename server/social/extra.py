import sys,json,re,requests

def get(endpoint,**params):
    r=requests.get(endpoint,params=params,timeout=10,allow_redirects=False)
    if r.status_code!=200:raise ValueError()
    return r

# Из HTML читаем только открытые подписи и агрегированные показатели.
def extra(tool,q):
    from bs4 import BeautifulSoup
    from datetime import datetime, timezone
    def date(stamp):
        return datetime.fromtimestamp(int(stamp),timezone.utc).isoformat()
    if tool=='instagram':
        url='https://www.instagram.com/p/'+q+'/'
        soup=BeautifulSoup(get(url+'embed/captioned/').content,'html.parser')
        def text(selector):
            node=soup.select_one(selector)
            return node.get_text(' ',strip=True) if node else ''
        author=text('.CaptionUsername') or text('.Username')
        if not author:return []
        stats=text('.SocialProof')
        comments=text('.CaptionComments')
        for node in soup.select('.CaptionUsername,.CaptionComments'):node.decompose()
        return [dict(author=author,text=text('.Caption'),activity=stats,comments=comments,url=url)]
    if tool in ('ttprofile','ttfeed'):
        url='https://www.tiktok.com/'+('foryou?lang=en' if tool=='ttfeed' else '@'+q)
        soup=BeautifulSoup(get(url).content,'html.parser')
        data=json.loads(soup.select_one('#__UNIVERSAL_DATA_FOR_REHYDRATION__').string)['__DEFAULT_SCOPE__']
        if tool=='ttprofile':
            profile=data['webapp.user-detail']['userInfo']
            user,stats=profile['user'],profile['stats']
            return [dict(author=user['uniqueId'],text=user.get('signature',''),followers=stats['followerCount'],
                         videos=stats['videoCount'],likes=stats['heartCount'],url=url)]
        rows=[]
        for item in data['webapp.foryou.video']['itemList'][:25]:
            author=item['author']['uniqueId']
            stats=item['stats']
            rows.append(dict(author=author,text=item.get('desc',''),date=date(item['createTime']),
                             views=stats['playCount'],likes=stats['diggCount'],replies=stats['commentCount'],
                             reposts=stats['shareCount'],url='https://www.tiktok.com/@'+author+'/video/'+item['id']))
        return rows
    if tool=='pinterest':
        import feedparser
        feed=feedparser.parse(get('https://www.pinterest.com/'+q+'/feed.rss').content)
        return [dict(text=r.title or BeautifulSoup(r.get('summary',''),'html.parser').get_text(' ',strip=True) or r.link,date=r.get('published',''),url=r.link) for r in feed.entries[:40]]
    if tool in ('vimeo','dailymotion'):
        host='https://vimeo.com/' if tool=='vimeo' else 'https://www.dailymotion.com/'
        url=host+('' if tool=='vimeo' else 'video/')+q
        r=get(host+('api/oembed.json' if tool=='vimeo' else 'services/oembed'),url=url).json()
        return [dict(text=r['title'],author=r.get('author_name',''),seconds=r.get('duration',''),url=url)]
    if tool=='hn':
        return [dict(text=i['title'],date=date(i['time']),votes=i.get('points'),replies=i.get('comments_count'),
                     url='https://news.ycombinator.com/item?id='+str(i['id'])) for i in get('https://api.hnpwa.com/v0/news/1.json').json()]
    if tool=='reddit':
        data=get('https://www.reddit.com/oembed',url='https://www.reddit.com/r/'+q+'/').json()
        link=BeautifulSoup(data['html'],'html.parser').select_one('blockquote a')
        if not link['href'].lower().startswith('https://www.reddit.com/r/'+q.lower()+'/'):return []
        return [dict(text=link.get_text(strip=True),author=data.get('author_name',''),url=link['href'])]
    if tool=='redditlinks':
        data=get('https://hn.algolia.com/api/v1/search',query='reddit.com/r/'+q,restrictSearchableAttributes='url',tags='story',hitsPerPage=50).json()
        rows=[]
        for item in data['hits']:
            match=re.match(r'^https?://(?:old\.|www\.)?reddit\.com/r/([a-z0-9_]+)/comments/([a-z0-9]+)/',item.get('url') or '',re.I)
            if match and match[1].lower()==q.lower():
                rows.append(dict(text=item['title'],date=item['created_at'],url='https://www.reddit.com/r/'+match[1]+'/comments/'+match[2]+'/'))
        return rows
    raise ValueError()

try:
    print(json.dumps(extra(*sys.argv[1:]),ensure_ascii=False))
except Exception:
    sys.exit(1)
