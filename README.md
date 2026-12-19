## Currently working urls:
```
admin/
list/                               accounts list. Excludes staff accounts
profile/<pk>/                       profile page. 404 for staff accounts
profile/me/                         logged in account
login/                              log in for non-staff accounts. uses phone number as username
password-setup/<uidb64>/<token>/    password setup link. to be distributed to attendees before game starts.
team/<pk>/                          team page. lists all members.
grids/                              list of grids. excludes unavailable grids
grid/<code>/                        grid view, lists challenges. i.e. grid/LEG-1/
challenge/<code>/                   challenge view. currently just embeds the relevant page of the pdf booklet. i.e. challenge/ANY-A1/
challenge/<code>/submissions/       lists all uploaded evidence for a challenge. shows only your team's evidence
submissions/                        list of all uploaded submissions. meant to be used for generic submissions, i.e. b-roll
```

## Future urls:
```
profile/<pk>/submissions            list of all an account's uploads.
profile/me/submissions              as above
team/<pk>/submissions               as above, for a team
judging/<code>/                     judge a challenge, where code is challenge code, i.e. judging/ANY-A1/
stats/                              some kinda stats. talk to cavan to design
```


# TODO:

Do something with models.account.create_invite_link()

figure out static files for production (whitenoise?)

configure media serving (i.e. how use MEDIA_URL) for production. currently done with django.conf.urls.static in urls.py.

consider moving BASE_URL out of settings.py and into something else that isnt default django settings? depends how many other custom settings it'll have

comment everything you've made already, idiot guy

add methods to challenge model to calculate max points and bonus points from scoringcriterion

need a home screen, i.e. shown at root url

figure out scraping metadata and thumbnails

figure out streaming (bunny stream?)

figure out where to serve images from. if using ionos then in the ionos server

how to encode the description into files for when they're downloaded? do i just save the files as the name?





# To Figure out:
1.  Media Upload

    https://www.youtube.com/watch?v=lKyH_ZGtvwM

    Can we store the media on google drive? This would simplify streaming immensely as well     https://django-googledrive-storage.readthedocs.io/en/latest/#

3.  Media Streaming


    https://www.youtube.com/watch?v=5q1ElZh90QQ

5.  Judging functions

6.  Challenges UI

7.  Scoring system

    Talk to Cavan

8.  UX

    Bootstrap?

9.  PWA on android and iphone

    https://pypi.org/project/django-pwa/
    
11. Push Notifications

    https://www.youtube.com/watch?v=grSfBbYuJ0I

    
12. Deployment on server

    Northflank has a free tier

---

Can this be beta tested at christmas?

STREAMING: £5pm https://bunny.net/stream/ 

HOSTING: £1pm https://www.ionos.co.uk/hosting/web-hosting

Need to look at predicted total file size of uploads to figure out best method for storage
