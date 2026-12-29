/* settype FILE...: marks pages as text that belongs to Orb, so that a double click opens them there. */
#include <StorageKit.h>
#include <stdio.h>

int main(int argc, char **argv)
{
	int done = 0;
	for (int i = 1; i < argc; i++) {
		record_ref r;
		if (get_ref_for_path(argv[i], &r)) { printf("no %s\n", argv[i]); continue; }
		BFile f(r);
		if (f.SetTypeAndApp('TEXT', 'BWEB')) printf("not set %s\n", argv[i]);
		else done++;
	}
	printf("%d pages\n", done);
	return 0;
}
