## Currently working urls:
```
admin/
profiles/                               accounts list. Excludes staff accounts
profiles/<pk>/                          profile page. 404 for staff accounts
profiles/<pk>/submissions/              list of all an account's submissions
profiles/me/                            logged in account
login/                                  log in for non-staff accounts. uses phone number as username
password-setup/<uidb64>/<token>/        password setup link. to be distributed to attendees before game starts.
teams/<pk>/                             team page. lists all members.
teams/<pk>/submissions/                 list of all a team's submissions
grids/                                  list of grids. excludes unavailable grids
grids/<code>/                           grid view, lists challenges. i.e. grid/LEG-1/
challenges/<code>/                      challenge view. currently just embeds the relevant page of the pdf i.e. challenge/ANY-A1/
challenges/<code>/submissions/          lists all uploaded evidence for a challenge. shows only your team's evidence
challenges/<code>/submissions/upload/   lists all uploaded evidence for a challenge. shows only your team's evidence
submissions/                            list of all uploaded submissions. meant to be used for generic submissions, i.e. b-roll
submissions/upload/                     upload a generic submission
profiles/me/submissions/upload/         redirects to above
profiles/me/submissions/                list of all the logged in user's submissions. NEED TO LINK TO UPLOAD
```


## Future urls:
```
teams/                              list of teams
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

figure out where to serve images from. if using ionos then in the ionos server. self-hosting?

how to encode the description into files for when they're downloaded? do i just save the files as the name?

add links everywhere - from challenge views to submissions, from submissions to upload, between teams on challenge submissions view

find a way to incorporate a create staff account form into admin

find a way to show challenges in a grid layout in GridAdmin form

saving in ChallengeModel, ScoringCriterion is spaghetti

refactor the save() and delete() of ScoringCriterion to be listeners instead? that way would handle queryset deletion, not that I expect anyone to do that. oh no they will definitely do that

go back and rewrite all templates with bootstrap elements. include pagination and filtering, searching(?), 

submissionlist should change title with scope. also, should display some information on 

format navbar - some of these important ones to the game should be images, and always visible. evenly spaced. replace 'bingo quest' with logo?

make about page with information about committee members, moths, useful information, emergency contacts, etc.

login button should change to logout if user already logged in

dark mode toggle?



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
