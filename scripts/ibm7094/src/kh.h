/* The museum's additions to s709: time as on the real machine, and what its lamps, tapes and paper show. */
extern int kh_paused (void);
extern int kh_held (int ch);
extern void kh_word (int ch, int udev, int forward);
extern void kh_gap (int ch, int dev, int length, int way);
extern void kh_wait (int ch, unsigned int ms);
extern int kh_ended;
#define KH_BACK (-1)
#define KH_ON 1
#define KH_REWIND 0
