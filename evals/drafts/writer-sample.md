We moved the billing job off cron last week. I'd put it off for a year (it worked, mostly) but the March outage was the third time a silent failure cost us a morning, and I was the one who got paged.

So now it runs on the queue. Retries are free. Alerts go to the channel, not to my phone. The migration took two days, which is one more than I told Dana, and most of the second day went on a timezone bug I'm still a bit embarrassed about.

Was it worth it? Yes. But I'd do it differently: move one customer first, watch it for a week, then the rest. We moved everyone at once and got lucky.

If you run anything on cron that touches money, go and look at what happens when it fails. Ours failed quietly. That's the bad kind.
