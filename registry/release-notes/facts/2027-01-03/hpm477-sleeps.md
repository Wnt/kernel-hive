# hpm477-sleeps: facts for release notes

**What changed for visitors:** nothing to see, and that is the point. The office printer in the 3D hall now sleeps when
nobody needs it, and prints as fast as before when somebody does.

**Under the hood:** the printer was the last machine that ran day and night, because the others print to it over the old
network while nobody looks at it. A small program beside it now listens to its network cable. The first packet of a print
job wakes the printer, in less than a tenth of a second, and the packet is still waiting for it when it does. A fax call, a
key on its panel or a sheet on its glass does the same. Asked only for its address, it goes on sleeping: the
listener answers for it. A pause in the middle of a job changes no pixel of the page.
