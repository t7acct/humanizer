We just shipped offline mode for Fernbank's field-inspection app, and I'm proud of this one.

The problem was simple to state. Inspectors at Calder Water were losing signal in 40% of their pump stations. A tool that needs a connection is a poor fit for a job that regularly takes you somewhere without one. Inspectors were working around it, and that meant extra trips back to sites.

So we built offline mode. Inspectors can now complete their work with no signal at all, and everything syncs when they're back online.

The hardest part was sync conflicts. When two versions of the same record disagree, it's tempting to let the software pick a winner. We decided against that. Fernbank keeps both versions and asks the inspector which one is right. They were on site and they know what they saw, so they make the call.

We didn't want to guess whether this would work, so we ran a beta for 6 weeks with 31 inspectors. The result that matters most to me: repeat site visits dropped from 14 a month to 3.

Offline mode went live on 3 March.

Huge credit to Odile Marchetti, our lead engineer, who led the build. With a team of 9, every project depends on people who care about the details, and Odile does. Thank you also to the Calder Water inspectors who put the beta through its paces and told us plainly what wasn't working.

If your team works somewhere the signal doesn't reach, I'd love to hear how you handle it today.
