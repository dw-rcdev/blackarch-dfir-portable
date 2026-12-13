# Workstation design and experiments

## System boundary

The workstation owns its USB disk. Attached disks are untrusted inputs. Case data needs a separate unlock step so routine maintenance can run with the vault closed. A compromised host firmware or a running system with privileged malware can undermine these controls. Use trusted lab hardware.

| Component | Proposed design | Reason |
| --- | --- | --- |
| Boot | Removable UEFI path and signed unified kernel images | Avoid a dependency on a particular PC’s boot entry |
| System | LUKS2 with writable Btrfs subvolumes | Preserve installed packages, user files and settings |
| Recovery | Paired system snapshot and matching kernel image | Avoid kernel and module mismatches after rollback |
| Cases | Separately encrypted volume, outside system snapshots | Keep case history independent of OS rollback |
| Distribution | Minimal Arch base with selected BlackArch forensic packages | Audit the package list and record exact versions |

Start with passphrase unlock to avoid binding the disk to one TPM. Keep recovery material and backups off the USB. Snapshots share the failure domain of the drive.

Record whether firmware actually trusts the signing key. Test enrolled lab keys and factory configurations separately. Record a rejected image as incompatible. Do not change a host’s key database or firmware policy as part of boot. A signed kernel alone leaves the writable root filesystem outside the verified boot chain.

## Experiment sequence

1. **Case handoff** — Use the synthetic fixture. Verify the unchanged copy, then edit, rename and remove files. Preserve the baseline independently. The test passes when the reported paths and exit codes match each change.
2. **Persistence** — Boot an x86-64 QEMU guest with OVMF and disposable disks. Install a benign package and save a preference and document. Reboot with a second virtual hardware profile. Verify all three and confirm the case vault remains locked.
3. **Write isolation** — Disable automount and automatic swap activation for attached media. Attach a synthetic disk before boot and repeat with hotplug. Capture guest block writes from the host and compare whole-disk hashes before and after shutdown. Require zero observed writes and equal digests. A matching digest alone misses transient writes.
4. **Recovery** — Interrupt a simulated update on a cloned VM disk. Restore the prior system and matching boot image. Check package state, user documents and the case baseline independently.
5. **Hardware** — Repeat on Intel and AMD lab PCs after VM validation. Measure five cold boots per configuration and report median and range. Test the USB with sacrificial data first. Use a validated hardware write blocker for original evidence.

## Results record

Publish the commit, package inventory, architecture, firmware policy, test fixture digest, instrumentation, observed results and failures. Omit serial numbers and personal identifiers. Record unsupported configurations alongside successes. No physical boot or write-isolation results have been collected yet.
