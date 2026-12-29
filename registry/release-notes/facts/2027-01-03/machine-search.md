# Machine search: facts for release notes

**What changed for visitors:** "Find a machine" in the hall finds every machine that answers to the word, with the best match first.
"win2" used to find fewer machines than "win2k", and "solaris" found one machine of seven. The list now only gets shorter as one
types, and words can be written together ("redhat") or as makers ("apple"). When a machine's name does not show why it was found,
the list says what it runs.

**Under the hood:** the hall, the 2D page and the admin's list of machines now share one matcher.
