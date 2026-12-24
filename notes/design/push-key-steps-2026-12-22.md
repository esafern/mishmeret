# The push key: the reviewer's steps

mishmeret-architect, 2026-12-22, for Board #154 A and #158 A (a USB security key); asked by mishmeret-operator's #2048.
The reviewer runs these in their own terminal, not in a role's pane. Pushes go on as today until step 5. From step 5
every push asks for a touch, Girsa's and Norm's too. The old login stays until step 7, so until then the way back is
its first three lines. Stop at the first step that does not show what it says, and tell the operator.

## 0. The key to buy

A USB security key that says FIDO2, with a plug that fits this Mac or its hub. One is enough: if it is lost, the way back
below needs only the GitHub login. Why not Touch ID: this Mac has no fingerprint set up and its lid is closed.

## 1. Keep a copy

    cp ~/.ssh/config ~/.ssh/config.before-push-key

## 2. Make the key

Plug it in. Apple's ssh does not talk to a USB key ("No FIDO SecurityKeyProvider specified", tried), so Homebrew's is
used; it is built with the library for such keys (libfido2). From then on a plain `ssh` in a terminal is Homebrew's too.

    brew install openssh
    /opt/homebrew/bin/ssh-keygen -t ed25519-sk -C push -f ~/.ssh/push_key

You see: a line asking you to touch the key, then a passphrase, asked twice. Leave it empty: the touch is the lock. It may
ask for the key's PIN, if you gave it one. Two files are made, `push_key` and `push_key.pub`; without the USB key the
first is of no use to anyone. If it says the key does not support this type, use `-t ecdsa-sk`.

## 3. Give GitHub the public half

    pbcopy < ~/.ssh/push_key.pub

On GitHub: Settings, SSH and GPG keys, New SSH key, type Authentication Key, paste.

## 4. Tell ssh to use it

`open -t ~/.ssh/config`. It has a `Host github.com` part, for a key GitHub does not list on the account. Replace that
part, its three lines too, with:

    Host github.com
      User git
      IdentityFile ~/.ssh/push_key
      IdentitiesOnly yes

The old `UseKeychain` line must go: it is Apple's alone, and Homebrew's ssh stops at it. Then:

    /opt/homebrew/bin/ssh -T github.com

You see: the key blinks and it waits for your touch; then GitHub greets you by name and says it gives no shell access.
That is a pass.

## 5. Send pushes through it

    git config --global url."ssh://github.com/".pushInsteadOf "https://github.com/"
    git config --global core.sshCommand /opt/homebrew/bin/ssh

Fetches stay as they are. Check, in any clone: `git remote get-url --push origin` starts with `ssh://github.com/`,
and `git remote get-url origin` with `https://`.

## 6. One real push, twice

Tell the operator, when it has a push you have approved. The first time, do not touch: it must fail, after a wait (how
long is not checked). The second time, touch: it must go through. If the first goes through, stop: the old login is still
in use.

From then on, touch the key only when the operator has just told you it is pushing. The key blinks and says nothing of who
asks or for what. A blink you do not expect: leave it, and tell the operator.

## 7. Only now, take the saved login away

WHAT GOES ON: every read. Girsa's fetches and its second book's (both repositories are private; Mishmeret's and Norm's
are public and need no login), Girsa's own push check, which asks `gh` whether the repository is private, and the
operators' other `gh` reads. No launchd job of the three projects reads GitHub: Girsa's traffic job reads its web host.

WHAT STOPS: every write through `gh`. Sessions have run 17 since September, on all three projects' repositories, three
releases and two rulesets among them. No token is made for them. To GitHub, the right to make a release and the right to
move a branch are one permission (Contents, write), so a token that can do the first can do the second, with no touch.
From here on these are yours, on GitHub's page, and nobody else's:

- A RELEASE. The operator pushes the tag (you touch the key), sees that GitHub has it, puts the release's notes on your
  clipboard, and gives you a link with the tag and the title filled in:
  `https://github.com/<owner>/<repository>/releases/new?tag=<tag>&title=<title>`. You paste the notes, see that the form
  takes the tag as one that exists, and press Publish release. If it offers to create the tag, stop and tell the
  operator: publishing would make a tag that never passed the key.
- ANYTHING ELSE THAT WRITES (a ruleset, a description, a pull request, a failed check run again): the operator gives you
  the page and what to enter or press.

Your other private repositories: their fetches over https stop here too. Give each the `ssh://github.com/` address, and
each fetch asks for a touch.

a. On GitHub: Settings, Developer settings, Fine-grained tokens, Generate. Resource owner: the organization that owns
   Girsa's repository. Repository access: only select repositories, Girsa's and its second book's. Permissions: Contents,
   Read-only; Pull requests, Read-only (Girsa's operator lists them); Metadata comes with them. Nothing that says write.
   Every such token also reads all public repositories. Its last day is a date for `expiring.py`.
b. Copy the token, then:

        gh auth logout --hostname github.com
        security delete-internet-password -s github.com
        pbpaste | gh auth login --hostname github.com --git-protocol https --with-token
        gh auth setup-git

   You see: the first says it logged out, and takes git's saved login with it; so the second may say the item could not
   be found, which is right. The last two say nothing.
c. Check: `gh auth status` shows the new token, `github_pat_...`. In Girsa's clone and in its second book's, `git fetch
   origin` passes and `gh repo view --json visibility` says PRIVATE.
d. Copy something else, so the token leaves the clipboard.

A role can now fetch with that login and cannot push with it (GitHub's rule for a read-only token; not tried here).
gh's manual warns that such a token can behave oddly in `gh`: a read that fails after this goes to the operator.

## The way back

    git config --global --unset url."ssh://github.com/".pushInsteadOf
    git config --global --unset core.sshCommand
    cp ~/.ssh/config.before-push-key ~/.ssh/config
    gh auth login --hostname github.com --git-protocol https --web
    gh auth setup-git

Then delete the key on GitHub (Settings, SSH and GPG keys), and the token.

## What was checked, and how

- READ: the manual pages of ssh-keygen, ssh_config and security on this Mac; gh's own help; what Homebrew's openssh is
  built with; and GitHub's pages on fine-grained tokens and hardware keys.
- TRIED: the address rewriting of step 5, on a scratch repository; `gh repo view` with the `ssh://github.com/` address,
  which Girsa's push check will now hand it (it answers); step 4's lines, as Apple's ssh reads them (`ssh -G`); that
  Apple's ssh has no USB key support; a key that asks at each use, on a scratch server
  (protect-the-thing-2026-12-22.md).
- READ 2026-12-24, for step 7 (#2349; it had said that every `gh` call of the operator's was a read, which was not
  counted, and was wrong): every shell command in the three projects' transcripts kept on this Mac, for `gh` calls that
  write (17); the three projects' committed files, for `gh` (one that writes: Norm's release page); GitHub's table of
  what each permission opens, and its page on a release form filled in by a link. That reading does not see a `gh` call
  inside a script file, and it misses at least one act: Norm's first release is on GitHub and in no transcript. The
  release link was not opened: it needs your login.
- NOT TRIED: a USB key (none was here), Homebrew's ssh (not installed), GitHub's side, and every line that changes
  something. They are the reviewer's. That Homebrew's ssh stops at `UseKeychain` is from memory.
