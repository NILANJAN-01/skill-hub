# Signing Your Work

Sign commits and tags so others can verify who made them. Git signs with GPG or, since 2.34, with an SSH key.

## SSH signing (simplest)

```sh
ssh-keygen -t ed25519 -C "you@example.com"
git config --global gpg.format ssh
git config --global user.signingkey ~/.ssh/id_ed25519.pub
```

## GPG signing

```sh
gpg --full-generate-key
gpg --list-secret-keys --keyid-format=long
git config --global user.signingkey KEYID
```

## Sign and verify

```sh
git commit -S -m "Signed commit"
git tag -s v1.5 -m "Signed release"
git config --global commit.gpgSign true
git config --global tag.gpgSign true
git tag -v v1.5
git log --show-signature -1
git merge --verify-signatures --ff-only feature
```

SSH verification needs a list of trusted keys, one `email key` per line:

```sh
echo "you@example.com $(cat ~/.ssh/id_ed25519.pub)" >> ~/.ssh/allowed_signers
git config --global gpg.ssh.allowedSignersFile ~/.ssh/allowed_signers
```

Add the public key to the hosting service as a **signing** key to get "Verified".

## Safety rules

- Never print, copy or commit a private key. Let the user type passphrases.
- Ask before changing global signing settings.

## Fixes

- `gpg failed to sign the data`: set `export GPG_TTY=$(tty)`; on Windows point `gpg.program` to the installed `gpg.exe`; check the key has not expired.
- `No secret key`: `user.signingkey` does not match any listed key.
- `gpg.ssh.allowedSignersFile needs to be configured`: create the file above.
- "Unverified" online: the commit email must match the key and the account.

## Related skills

- `git-getting-started` (tagging) - Tagging
- `git-collaboration` (distributed-git-maintaining-a-project) - Maintaining a Project
- `git-customization` (configuration) - Git Configuration
- `git-collaboration` (distributed-git-contributing-to-a-project) - Contributing to a Project

More detail, only when this page is not enough: [playbook.md](playbook.md) (concepts and walk-throughs from the book) and [source-text.md](source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 242-245, CC BY-NC-SA 3.0._
