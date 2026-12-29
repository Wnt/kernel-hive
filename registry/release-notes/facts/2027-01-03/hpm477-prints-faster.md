# hpm477: a web page prints in two thirds of the time

A colour web page of two sheets from Voyager came out of the office printer in 26 seconds, both
sheets together. Since 30 December 2026 it takes 19, and the first sheet comes after 16. (Measured
from the job's first byte, on a clone at a light load; the first job after a cold boot went from 42
to 28.)

Two causes. The emulated video hardware computed the colours of each strip pixel by pixel, and now
does so for each run of equal pixels, with the same bytes as the result. And a finished sheet waited
inside the printer while the next page was drawn; now it comes out first.
