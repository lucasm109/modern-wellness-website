"""Generate deterministic launch-domain SEO metadata without changing visible content."""
from pathlib import Path
import html,json,re
from xml.etree.ElementTree import Element,SubElement,ElementTree
ROOT=Path(__file__).resolve().parents[1]
BASE='https://www.modernwellspa.com'
PAGES={
'index.html':('Modern Wellness | Wellness Spa in Framingham, MA','Find your reset at Modern Wellness in Framingham, MA. Explore wellness therapies, 3-hour day passes, individual sessions, memberships, and private events.'),
'framingham.html':('Framingham Wellness Spa, Therapies & Pricing | Modern Wellness','Explore Modern Wellness in Framingham: sauna, cold plunge, salt therapy and more. Compare 3-hour day passes, individual sessions, memberships and pricing.'),
'experiences.html':('Wellness Therapies in Framingham | Modern Wellness','Explore sauna, cold plunge, compression and other wellness experiences. Plan your visit to our Framingham Longevity Spa.'),
'faq.html':('Visit FAQs, Reservations & What to Bring | Modern Wellness','Plan your Modern Wellness visit with answers about booking, walk-ins, day passes, private sessions and what to bring to Framingham.'),
'pricing.html':('Framingham Spa Pricing | Modern Wellness','Explore Framingham 3-hour day passes, individual sessions, memberships, and premium therapies.'),
'newsletter.html':('Modern Moments Newsletter | Modern Wellness','Stay connected with Modern Wellness. Learn how to join Modern Moments for news and updates from our Framingham spa.')}
EXTRA=json.loads((ROOT/'seo/generated-pages.json').read_text())
PAGES.update({name:(data['title'],data['description']) for name,data in EXTRA.items()})
NOINDEX={'newsletter.html','404.html'}
def url(name):return BASE+(EXTRA[name]['path'] if name in EXTRA else ('/' if name=='index.html' else '/'+name))
def business(key,name,street,city,zip,phone,image,social):
 return {'@type':'DaySpa','@id':BASE+'/#'+key,'name':name,'url':url(key+'.html'),'telephone':phone,'image':BASE+'/'+image,'address':{'@type':'PostalAddress','streetAddress':street,'addressLocality':city,'addressRegion':'MA','postalCode':zip,'addressCountry':'US'},'sameAs':[social],'parentOrganization':{'@id':BASE+'/#organization'}}
locations=[business('framingham','Modern Wellness Longevity Spa','1644 Concord St. (Mill 1)','Framingham','01702','+1-781-400-0594','salt.jpg','https://www.instagram.com/modernwellspa/')]
for name,(title,description) in PAGES.items():
 p=ROOT/'dist'/name;s=p.read_text()
 s=re.sub(r'<title>.*?</title>','<title>'+html.escape(title)+'</title>',s, count=1)
 s=re.sub(r'<meta name="description" content="[^"]*">','<meta name="description" content="'+html.escape(description,quote=True)+'">',s,count=1)
 s=re.sub(r'<!-- SEO START -->.*?<!-- SEO END -->','',s,flags=re.S)
 graph=[{'@type':'Organization','@id':BASE+'/#organization','name':'Modern Wellness','url':BASE+'/','logo':BASE+'/wordmark.svg'},{'@type':'WebSite','@id':BASE+'/#website','url':BASE+'/','name':'Modern Wellness'},{'@type':'WebPage','@id':url(name)+'#webpage','url':url(name),'name':title,'description':description,'isPartOf':{'@id':BASE+'/#website'}}]
 if name=='index.html':graph+=locations
 elif name in ('framingham.html',):graph += [b for b in locations if b['url']==url(name)]
 tags='<!-- SEO START --><link rel="canonical" href="'+url(name)+'">'
 if name in NOINDEX:tags+='<meta name="robots" content="noindex, follow">'
 for prop,value in [('og:type','website'),('og:site_name','Modern Wellness'),('og:title',title),('og:description',description),('og:url',url(name)),('og:image',BASE+'/salt.jpg')]:tags+='<meta property="'+prop+'" content="'+html.escape(value,quote=True)+'">'
 tags+='<script type="application/ld+json">'+json.dumps({'@context':'https://schema.org','@graph':graph},separators=(',',':'))+'</script><!-- SEO END -->'
 s=s.replace('</head>',tags+'</head>');p.write_text(s)
root=Element('urlset',xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
for name in PAGES:
 if name not in NOINDEX:SubElement(SubElement(root,'url'),'loc').text=url(name)
ElementTree(root).write(ROOT/'dist/sitemap.xml',encoding='utf-8',xml_declaration=True)
(ROOT/'dist/robots.txt').write_text('User-agent: *\nAllow: /\n\nSitemap: '+BASE+'/sitemap.xml\n')
