"""Маршрутизация дополнительных методов общего API. Неизвестный метод никогда не выбирает модуль."""

TELEGRAM={"tgsearch","tgpost","tgchannels","tgfeed","tgtop","tglinks"}
VIDEOS={"ytsearch","ytchannels","ytinfo","ytplaylist","ytchanneltop","dmsearch","ttinfo",
        "igpreview","igprofiles","igposts","xpost","peersearch"}
RSS={"newssearch","mediumtag","mediumauthor","substack","vimeofeed","dmfeed"}


def fetch(tool,q,country,options):
    kind=options.get('kind','')
    if tool in {"rusearch","ruchannel","ruvideo","rucomments"}:
        from catalog_rutube import fetch as rutube
        return rutube(tool,q)
    if tool in {"pressfeed","nhlgames","nhlstandings"}:
        from catalog_press import fetch as press
        return press(tool,q,options.get("term",""))
    if tool in {"coursera","mitcourses","tasty","ingredients"}:
        from catalog_learning import fetch as learning
        return learning(tool,q,kind)
    if tool in {"rates","currencycalc","ratehistory"}:
        from catalog_currency import fetch as currency
        return currency(tool,q)
    if tool in {"countries","postal","carmodels","cartypes"}:
        from catalog_lookup import fetch as lookup
        return lookup(tool,q)
    if tool in {"weather","weatherdays"}:
        from catalog_weather import fetch as weather
        return weather(tool,q)
    if tool in {"vkgroup","vkposts","okgroup","okposts","groupcompare","communityfeed"}:
        from catalog_groups import fetch as groups
        return groups(tool,q,options.get("term",""))
    if tool in {"patreon","patreontop"}:
        from catalog_patrons import fetch as patrons
        return patrons(tool,q)
    if tool in {"behance","wpplugins","wpthemes","wppatterns","atlassian"}:
        from catalog_creative import fetch as design
        return design(tool,q)
    if tool in {"books","bookeditions","applebooks"}:
        from catalog_books import fetch as books
        return books(tool,q,country)
    if tool in {"products","foodprices","gamedeals"}:
        from catalog_market import fetch as market
        return market(tool,q)
    if tool in {"realty","rents"}:
        from catalog_housing import fetch as housing
        return housing(tool,q)
    if tool in {"brandfind","brandlinks","brandaudience"}:
        from catalog_brands import fetch as brands
        return brands(tool,q)
    if tool in {"fbpages","snapprofile","snapspotlight","twitch","discord","linktree"}:
        from catalog_community import facebook,snapchat,discord,twitch,linktree
        if tool.startswith("snap"):
            return snapchat(tool,q)
        return {"fbpages":facebook,"discord":discord,"twitch":twitch,"linktree":linktree}[tool](q)
    if tool in {"photosearch","wikiimages"}:
        from catalog_images import article,photos
        return article(q,kind) if tool=="wikiimages" else photos(q)
    if tool in {"pinterest","pinboards","pinfeed"}:
        from catalog_feeds import pinterest
        return pinterest(tool,q,options.get("term",""))
    if tool in {"tumblr","letterboxd","urban","bilivideo","bilipopular"}:
        from catalog_feeds import feed,dictionary,bilibili
        if tool in {"tumblr","letterboxd"}:
            return feed(tool,q)
        if tool in {"bilivideo","bilipopular"}:
            return bilibili(tool,q)
        return dictionary(q)
    if tool in {"wpmeetups","conferences"}:
        from catalog_events import meetups,conferences
        return meetups(q) if tool=="wpmeetups" else conferences(q,kind)
    if tool in TELEGRAM:
        from catalog_telegram import fetch as telegram
        return telegram(tool,q,options.get("term",""),options.get("before",0))
    if tool in VIDEOS:
        from catalog_video import fetch as video
        return video(tool,q)
    if tool in {"citysearch","places","wikinear","airports","airdistance"}:
        from catalog_places import fetch as travel
        return travel(tool,q,kind)
    if tool in {"bskyfind","bskyprofile","bskyfeeds","bskytop"}:
        from catalog_networks import blue
        return blue(tool,q)
    if tool in {"mastofind","mastofeed","mastotags","mastodiscuss"}:
        from catalog_networks import mastodon
        return mastodon(tool,q)
    if tool in {"gitsearch","gitcontributors","gitreleases"}:
        from catalog_networks import github
        return github(tool,q)
    if tool=="threads":
        from catalog_networks import threads
        return threads(q)
    if tool=="ttcompare":
        from catalog_networks import tiktok
        return tiktok(q)
    if tool in {"jobs","companyjobs"}:
        from catalog_work import jobs,board
        return jobs(q) if tool=="jobs" else board(q,kind)
    if tool in {"steamsearch","steamgame","steamreviews"}:
        from catalog_entertainment import steam
        return steam(tool,q,kind)
    if tool in {"podsearch","episodes","albums"}:
        from catalog_entertainment import apple
        return apple(tool,q,country)
    if tool in {"imdbsearch","moviedetails"}:
        from catalog_entertainment import imdb
        return imdb(tool,q)
    if tool in {"showsearch","showepisodes"}:
        from catalog_entertainment import shows
        return shows(tool,q)
    if tool in RSS:
        from catalog_reading import rss
        return rss(tool,q,country)
    if tool=="wikisearch":
        from catalog_reading import wiki
        return wiki(q,kind)
    if tool=="suggest":
        from catalog_reading import suggestions
        return suggestions(q,kind)
    if tool=="flickr":
        from catalog_reading import flickr
        return flickr(q)
    raise ValueError("Неизвестный метод")
