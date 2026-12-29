/*
 * Writer: a small word processor for BeOS 1.1d7, made for the museum. No word processor of
 * its day is known to run on this release, and the release itself cannot print.
 *
 * One font, size and alignment for the whole text. The page on the screen is as wide as the
 * text on paper, one dot a point, so the lines break alike on both. Print sends PostScript to
 * the office printer. Documents are plain text, and Edit opens them too.
 *
 * Built in the guest by install.sh.
 */
#include <AppKit.h>
#include <InterfaceKit.h>
#include <StorageKit.h>
#include <KernelKit.h>
#include <socket.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define PRINTER 0x0a630032 /* 10.99.0.50 */
#define PORT 9100

/* A4 in points */
#define PAGE_W 595
#define PAGE_H 842
#define MARGIN 64
#define TEXT_W (PAGE_W - 2 * MARGIN)
#define TEXT_H (PAGE_H - 2 * MARGIN)
#define EDGE 24 /* white beside the text on the screen */

enum { NEW = 'newd', OPEN = 'opnd', SAVE = 'savd', SAVEAS = 'svas', PRINT = 'prnt',
       FONT = 'font', SIZE = 'size', ALIGN = 'alig', ALL = 'sall' };

static const struct { const char *label, *screen, *paper; } fonts[] = {
	{ "Arial", "Arial MT", "Helvetica" },
	{ "Arial Bold", "Arial MT Bold", "Helvetica-Bold" },
	{ "Times New Roman", "Times New Roman", "Times-Roman" },
	{ "Courier New", "Courier New", "Courier" },
};
static const int sizes[] = { 9, 10, 12, 14, 18, 24, 36 };
static const char *const aligns[] = { "Left", "Right", "Center" };

#define COUNT(a) ((int)(sizeof(a) / sizeof((a)[0])))

struct Job { char *data; long length; };

class Page : public BTextView {
public:
	Page(BRect r) : BTextView(r, "page", BRect(EDGE, 12, EDGE + TEXT_W, r.bottom),
		B_FOLLOW_ALL, B_WILL_DRAW | B_PULSE_NEEDED | B_FRAME_EVENTS), changed(FALSE) {}
	virtual void KeyDown(ulong key) { changed = TRUE; BTextView::KeyDown(key); }
	virtual void Cut(BClipboard *c) { changed = TRUE; BTextView::Cut(c); }
	virtual void Paste(BClipboard *c) { changed = TRUE; BTextView::Paste(c); }
	virtual void FrameResized(float w, float h) { BTextView::FrameResized(w, h); Lay(); }
	void Lay() { SetTextRect(BRect(EDGE, 12, EDGE + TEXT_W, Bounds().Height())); }
	bool changed;
};

class Window : public BWindow {
public:
	Window(BRect r);
	void Load(record_ref ref);
	virtual void MessageReceived(BMessage *m);
	virtual void SaveRequested(record_ref dir, const char *name);
	virtual bool QuitRequested();
	virtual void WindowActivated(bool on);
private:
	void Mark(BMenu *menu, int n);
	void Dress();
	bool MayDrop();
	void Write(BFile *f);
	void Name(const char *n);
	void Print();
	Page *page;
	BMenu *fontMenu, *sizeMenu, *alignMenu;
	int font, size, align;
	bool named;
	record_ref file;
	char title[B_FILE_NAME_LENGTH + 1];
};

class App : public BApplication {
public:
	App() : BApplication('WRTR') { window = new Window(BRect(110, 60, 110 + TEXT_W + 2 * EDGE + 15, 600)); window->Show(); }
	virtual void RefsReceived(BMessage *m);
	virtual void AboutRequested();
	Window *window;
};

static void say(const char *text)
{
	(new BAlert("", text, "OK"))->Go();
}

static BMenuItem *item(const char *label, ulong what, int n = 0, char key = 0)
{
	BMessage *m = new BMessage(what);
	m->AddLong("n", n);
	return new BMenuItem(label, m, key);
}

Window::Window(BRect r) : BWindow(r, "Untitled", B_DOCUMENT_WINDOW, 0),
	font(2), size(2), align(0), named(FALSE)
{
	int i;
	char s[8];
	BRect b = Bounds();
	strcpy(title, "Untitled");
	Lock();

	BMenuBar *bar = new BMenuBar(BRect(0, 0, b.right, 18), "bar");
	BMenu *m = new BMenu("File");
	m->AddItem(item("New", NEW, 0, 'N'));
	m->AddItem(item("Open...", OPEN, 0, 'O'));
	m->AddSeparatorItem();
	m->AddItem(item("Save", SAVE, 0, 'S'));
	m->AddItem(item("Save As...", SAVEAS));
	m->AddSeparatorItem();
	m->AddItem(item("Print", PRINT, 0, 'P'));
	m->AddSeparatorItem();
	m->AddItem(item("Quit", B_QUIT_REQUESTED, 0, 'Q'));
	bar->AddItem(m);

	BMenu *edit = new BMenu("Edit");
	edit->AddItem(item("Cut", B_CUT, 0, 'X'));
	edit->AddItem(item("Copy", B_COPY, 0, 'C'));
	edit->AddItem(item("Paste", B_PASTE, 0, 'V'));
	bar->AddItem(edit);

	fontMenu = new BMenu("Font");
	for (i = 0; i < COUNT(fonts); i++) fontMenu->AddItem(item(fonts[i].label, FONT, i));
	bar->AddItem(fontMenu);
	sizeMenu = new BMenu("Size");
	for (i = 0; i < COUNT(sizes); i++) { sprintf(s, "%d", sizes[i]); sizeMenu->AddItem(item(s, SIZE, i)); }
	bar->AddItem(sizeMenu);
	alignMenu = new BMenu("Align");
	for (i = 0; i < COUNT(aligns); i++) alignMenu->AddItem(item(aligns[i], ALIGN, i));
	bar->AddItem(alignMenu);
	AddChild(bar);

	float top = bar->Frame().bottom + 1;
	page = new Page(BRect(0, top, b.right - B_V_SCROLL_BAR_WIDTH, b.bottom - B_H_SCROLL_BAR_HEIGHT));
	AddChild(new BScrollView("scroll", page, B_FOLLOW_ALL, 0, TRUE, TRUE, FALSE));
	edit->SetTargetForItems(page);
	edit->AddItem(item("Select All", ALL, 0, 'A'));
	page->SetWordWrap(TRUE);
	page->SetViewColor(255, 255, 255);
	page->MakeFocus();
	Dress();
	Unlock();
}

void Window::WindowActivated(bool on)
{
	if (on) page->MakeFocus();
}

void Window::Mark(BMenu *menu, int n)
{
	for (int i = 0; i < menu->CountItems(); i++) menu->ItemAt(i)->SetMarked(i == n);
}

void Window::Dress()
{
	page->SetFontName(fonts[font].screen);
	page->SetFontSize(sizes[size]);
	page->SetAlignment(align == 0 ? B_ALIGN_LEFT : align == 1 ? B_ALIGN_RIGHT : B_ALIGN_CENTER);
	page->Lay();
	page->Invalidate();
	Mark(fontMenu, font);
	Mark(sizeMenu, size);
	Mark(alignMenu, align);
}

void Window::Name(const char *n)
{
	strncpy(title, n, B_FILE_NAME_LENGTH);
	title[B_FILE_NAME_LENGTH] = 0;
	SetTitle(title);
}

/* May the text on the page be thrown away? */
bool Window::MayDrop()
{
	if (!page->changed) return TRUE;
	return (new BAlert("", "The text has not been saved.", "Go back", "Throw it away"))->Go() == 1;
}

void Window::Load(record_ref ref)
{
	if (!Lock()) return;
	if (MayDrop()) {
		BFile f(ref);
		char name[B_FILE_NAME_LENGTH + 1];
		if (f.Open(B_READ_ONLY) == B_NO_ERROR) {
			long n = f.Size();
			char *text = (char *)malloc(n + 1);
			if (text) {
				n = f.Read(text, n);
				if (n < 0) n = 0;
				page->SetText(text, n);
				free(text);
				f.GetName(name);
				Name(name);
				file = ref;
				named = TRUE;
				page->changed = FALSE;
				Dress();
			}
			f.Close();
		} else
			say("The file cannot be opened.");
	}
	Unlock();
}

void Window::Write(BFile *f)
{
	if (f->Open(B_READ_WRITE) == B_NO_ERROR) {
		long n = page->TextLength();
		f->SetSize(0);
		if (f->Write(page->Text(), n) == n) page->changed = FALSE;
		f->Close();
		f->SetTypeAndApp('TEXT', 'WRTR');
	}
	if (page->changed) say("The text could not be saved.");
}

void Window::SaveRequested(record_ref dir, const char *name)
{
	BDirectory d(dir);
	BFile f;
	long e = d.Contains(name) ? d.GetFile(name, &f) : d.Create(name, &f);
	if (e != B_NO_ERROR) { say("The file cannot be made."); return; }
	page->changed = TRUE;
	Write(&f);
	if (page->changed) return;
	file = f.Record()->Ref();
	named = TRUE;
	Name(name);
}

static long send_job(void *arg)
{
	Job *job = (Job *)arg;
	struct sockaddr_in to;
	long sent = 0;
	int s = socket(AF_INET, SOCK_STREAM, 0);
	memset(&to, 0, sizeof(to));
	to.sin_family = AF_INET;
	to.sin_port = htons(PORT);
	to.sin_addr.s_addr = htonl(PRINTER);
	if (s >= 0 && connect(s, (struct sockaddr *)&to, sizeof(to)) >= 0)
		while (sent < job->length) {
			long n = job->length - sent;
			n = send(s, job->data + sent, n > 1024 ? 1024 : n, 0);
			if (n <= 0) break;
			sent += n;
		}
	if (s >= 0) closesocket(s);
	if (sent < job->length) say("The printer does not answer.");
	free(job->data);
	delete job;
	return 0;
}

void Window::Print()
{
	const char *text = page->Text();
	long length = page->TextLength(), lines = page->CountLines(), line, i;
	float high = page->LineHeight();
	int perPage = (int)(TEXT_H / high), sheet = 0;
	Job *job = new Job;
	/* A letter takes four bytes at most, and a line has some around it. */
	char *p = job->data = (char *)malloc(4096 + 4 * length + 64 * lines + 128 * (lines / perPage + 2));
	if (!p) { say("Too long to print."); delete job; return; }

	p += sprintf(p, "%%!PS-Adobe-3.0\n%%%%Title: BeBox\n%%%%Creator: Writer, BeOS 1.1d7\n%%%%EndComments\n"
		"<< /PageSize [%d %d] >> setpagedevice\n"
		"/F /%s findfont dup length dict begin {1 index /FID ne {def} {pop pop} ifelse} forall\n"
		"/Encoding ISOLatin1Encoding def currentdict end definefont pop\n"
		"/F findfont %d scalefont setfont\n"
		"/L {%d exch moveto show} def\n"
		"/R {%d exch moveto dup stringwidth pop neg 0 rmoveto show} def\n"
		"/C {%g exch moveto dup stringwidth pop 2 div neg 0 rmoveto show} def\n",
		PAGE_W, PAGE_H, fonts[font].paper, sizes[size], MARGIN, PAGE_W - MARGIN, PAGE_W / 2.0);

	BRect r = page->TextRect();
	for (line = 0; line < lines; line++) {
		int row = (int)(line % perPage);
		long from = page->IndexAtPoint(-10000, r.top + line * high + high / 2);
		long to = line + 1 < lines ? page->IndexAtPoint(-10000, r.top + (line + 1) * high + high / 2) : length;
		if (row == 0) {
			if (sheet++) p += sprintf(p, "showpage\n");
			p += sprintf(p, "%%%%Page: %d %d\n", sheet, sheet);
		}
		while (to > from && (text[to - 1] == '\n' || text[to - 1] == ' ')) to--;
		if (to <= from) continue;
		*p++ = '(';
		for (i = from; i < to; i++) {
			unsigned char c = text[i];
			if (c == '\t') { memcpy(p, "    ", 4); p += 4; }
			else if (c == '(' || c == ')' || c == '\\') { *p++ = '\\'; *p++ = c; }
			else if (c >= 127) p += sprintf(p, "\\%03o", c);
			else if (c >= 32) *p++ = c;
		}
		p += sprintf(p, ") %g %c\n", PAGE_H - MARGIN - (row + 0.8) * high, "LRC"[align]);
	}
	p += sprintf(p, "showpage\n%%%%EOF\n\004");
	job->length = p - job->data;
	resume_thread(spawn_thread(send_job, "print", B_NORMAL_PRIORITY, job));
}

void Window::MessageReceived(BMessage *m)
{
	long n = m->FindLong("n");
	switch (m->what) {
	case NEW:
		if (!MayDrop()) break;
		page->SetText("");
		page->changed = named = FALSE;
		Name("Untitled");
		break;
	case OPEN:
		be_app->RunFilePanel("Open");
		break;
	case SAVE:
		if (named) {
			BFile f(file);
			page->changed = TRUE;
			Write(&f);
			break;
		}
		/* fall through */
	case SAVEAS:
		RunSavePanel(title);
		break;
	case ALL:
		page->SelectAll();
		break;
	case PRINT:
		Print();
		break;
	case FONT: font = (int)n; Dress(); break;
	case SIZE: size = (int)n; Dress(); break;
	case ALIGN: align = (int)n; Dress(); break;
	default:
		BWindow::MessageReceived(m);
	}
}

bool Window::QuitRequested()
{
	if (!MayDrop()) return FALSE;
	be_app->PostMessage(B_QUIT_REQUESTED);
	return TRUE;
}

void App::RefsReceived(BMessage *m)
{
	window->Load(m->FindRef("refs"));
}

void App::AboutRequested()
{
	say("Writer, a small word processor made for this museum's BeBox. It prints on the office printer.");
}

int main()
{
	App app;
	app.Run();
	return 0;
}
