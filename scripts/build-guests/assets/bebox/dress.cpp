/*
 * dress FROM TO: gives Writer (TO) its signature and its icons. They are those of Be's Edit
 * (FROM, already on the machine) with a blue pad for the yellow one.
 */
#include <StorageKit.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(int argc, char **argv)
{
	record_ref a, b;
	if (argc != 3 || get_ref_for_path(argv[1], &a) || get_ref_for_path(argv[2], &b)) return 1;
	BResourceFile from(a), to(b);
	if (from.Open(B_READ_ONLY) || to.Open(B_READ_WRITE)) { printf("open\n"); return 1; }
	ulong type;
	long id, size;
	char *name;
	for (long i = 0; from.GetResourceInfo(i, &type, &id, &name, &size); i++) {
		unsigned char *p = (unsigned char *)malloc(size);
		if (from.ReadResource(type, id, p, 0, size) < 0) { printf("read\n"); return 1; }
		if (type == 'APPI') memcpy(p, "WRTR", 4);
		else {
			long side = size == 1024 ? 32 : 16;
			if (name && !strcmp(name, "BAPP"))
				for (long n = side * side * 5 / 8; n < size; n++)
					if (p[n] >= 0xfa && p[n] <= 0xfd) p[n] = 0x20 + (0xfd - p[n]);
		}
		printf("%.4s %ld %ld\n", (char *)&type, id, size);
		if (to.AddResource(type, id, p, size, name) < 0) { printf("add\n"); return 1; }
		free(p);
	}
	from.Close();
	to.Close();
	BFile f(b);
	return f.SetTypeAndApp('BAPP', 'WRTR') != 0;
}
