/*
 * hpm477_transport.cpp - a BeOS R5 printer transport that sends each job to the
 * museum's HP Color LaserJet M477, raw port 9100.
 *
 * R5 brings a PostScript driver, but its own transports are the parallel, serial and
 * USB ports, a file, and AppleTalk. print_server loads the transport named in the
 * printer's attributes, calls init_transport() for each job and writes the driver's
 * output to the BDataIO it gets.
 *
 * Build in the guest (the R5 Development package, gcc 2.9-beos-991026):
 *   gcc -O2 -nostart -Xlinker -soname="HP M477" -o "HP M477" hpm477_transport.cpp -lbe -lnet
 * and put it in /boot/home/config/add-ons/Print/transport/.
 */
#include <DataIO.h>
#include <Message.h>
#include <OS.h>
#include <errno.h>
#include <netinet/in.h>
#include <socket.h>
#include <string.h>

static const uint8 kPrinter[4] = {10, 99, 0, 50};
static const int kPort = 9100;

class Transport : public BDataIO {
public:
	Transport() : fSocket(-1)
	{
		struct sockaddr_in to;
		memset(&to, 0, sizeof(to));
		to.sin_family = AF_INET;
		to.sin_port = htons(kPort);
		memcpy(&to.sin_addr, kPrinter, 4);
		/* The printer takes one job at a time. */
		for (int tries = 0; tries < 20 && fSocket < 0; tries++) {
			fSocket = socket(AF_INET, SOCK_STREAM, 0);
			if (fSocket >= 0 && connect(fSocket, (struct sockaddr *)&to, sizeof(to)) < 0) {
				closesocket(fSocket);
				fSocket = -1;
				snooze(3000000);
			}
		}
	}

	virtual ~Transport()
	{
		if (fSocket >= 0)
			closesocket(fSocket);
	}

	bool Ok() const { return fSocket >= 0; }

	virtual ssize_t Read(void *, size_t) { return 0; }

	virtual ssize_t Write(const void *buffer, size_t size)
	{
		const char *from = (const char *)buffer;
		size_t left = size;

		while (left > 0) {
			int sent = send(fSocket, from, left > 4096 ? 4096 : left, 0);
			if (sent <= 0)
				return B_ERROR;
			from += sent;
			left -= sent;
		}
		return size;
	}

private:
	int fSocket;
};

static Transport *gTransport = NULL;

extern "C" _EXPORT BDataIO *init_transport(BMessage *)
{
	delete gTransport;
	gTransport = new Transport();
	if (!gTransport->Ok()) {
		delete gTransport;
		gTransport = NULL;
	}
	return gTransport;
}

extern "C" _EXPORT void exit_transport()
{
	delete gTransport;
	gTransport = NULL;
}
