# Получаем только открытые данные. Адрес сервера задаётся здесь.
import sys, json, re, itertools
import requests
from xml.etree import ElementTree as ET

def get(url, **params):
    response = requests.get(url, params=params, timeout=7, allow_redirects=False)
    if response.status_code != 200:
        raise ValueError()
    return response

def collect(tool, q):
    if tool == 'comments':
        from youtube_comment_downloader import YoutubeCommentDownloader
        data = YoutubeCommentDownloader().get_comments(q)
        return [dict(author=r['author'],text=r['text'],votes=r['votes'],replies=r['replies'],url='https://www.youtube.com/watch?v='+q+'&lc='+r['cid']) for r in itertools.islice(data,50)]
    if tool == 'subtitles':
        from youtube_transcript_api import YouTubeTranscriptApi
        tracks = YouTubeTranscriptApi().list(q)
        try:
            track = tracks.find_transcript(['ru','en'])
        except Exception:
            track = next(iter(tracks))
        return [dict(seconds=round(row.start,2),text=row.text,language=track.language_code) for row in track.fetch()][:5000]
    if tool == 'channel':
        root = ET.fromstring(get('https://www.youtube.com/feeds/videos.xml',channel_id=q).content)
        return [dict(text=e.findtext('{*}title'),date=e.findtext('{*}published'),views=int(e.find('.//{*}statistics').get('views',0)),url=e.find('{*}link').get('href')) for e in root.findall('{*}entry')]
    if tool == 'bluesky':
        data = get('https://public.api.bsky.app/xrpc/app.bsky.feed.getAuthorFeed',actor=q,limit=30,filter='posts_no_replies').json()
        rows=[]
        for item in data['feed']:
            p=item['post']
            if p['author']['handle'].lower()!=q.lower():continue
            rows.append(dict(text=p['record'].get('text',''),date=p['record']['createdAt'],likes=p['likeCount'],replies=p['replyCount'],reposts=p['repostCount'],url='https://bsky.app/profile/'+q+'/post/'+p['uri'].split('/')[-1]))
        return rows
    if tool == 'trends':
        return [dict(text='#'+t['name'],posts=sum(int(x['uses']) for x in t['history'][:7]),url=t['url']) for t in get('https://mastodon.social/api/v1/trends/tags',limit=20).json()]
    if tool == 'tiktok':
        url='https://www.tiktok.com/'+q
        r=get('https://www.tiktok.com/oembed',url=url).json()
        return [dict(text=r['title'],author=r['author_name'],url=url)]
    raise ValueError()

try:
    print(json.dumps(collect(*sys.argv[1:]),ensure_ascii=False))
except Exception:
    sys.exit(1)
