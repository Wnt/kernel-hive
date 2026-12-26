# proliant380: facts for release notes

**What changed for visitors:** the Compaq ProLiant DL380, an office server of 2000, runs Windows 2000 Server with Active Directory.
The directory holds an invented company, Aldermoor Instruments, with 67 people. A visitor can browse the departments and
create a user account for themselves in the folder Visitors. A reset takes it away again.

**Under the hood:** an ordinary PC in QEMU on KVM, not Compaq's hardware. It is a domain controller, so it is on no network. Its clock starts on
16 March 2001 after each reset, together with the directory, so that Kerberos always agrees with itself.
