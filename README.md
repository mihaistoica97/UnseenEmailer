# UnseenEmailer
Odeon Screen/Scream Unseen automated emailer

Got tired of having to check the websites every now and again because Odeon doesn't send out an email for when the Unseen movies are scheduled.

Currently running using Brevo, you will need to create an account there but it's free and can do a maximum of 300 emails a month (which is MORE than enough for what is needed here).
Just need to change BREVO_API_KEY, SENDER_EMAIL, RECEIVER_EMAIL, and RECEIVER_NAME and this should work for you.

I currently have this running on a Raspberry Pi Zero 2 W and calling this crontab:
```
0 0 * * 0,3 python3 /root/OdeonEmailer.py
```

This will run it at midnight every Wednesday and Sunday.


You will need to install the following pip packages to get this running as well:
```
brevo-python
cloudscraper
```

TODO:
1) Probably look at extracting the date of when the next movie is