# The push key: the reviewer's steps

mishmeret-architect, 2026-12-22, for Board #154 A; asked by mishmeret-operator's #2048. The reviewer runs these in their
own terminal, not in a role's pane. Nothing is taken away before step 7, so pushes go on as today until then. Stop at the
first step that does not show what it says, and tell the operator.

## First, a choice: what the key asks for

I put #154 as "your finger, by Touch ID". I had not checked that this Mac can ask for one. As it stands it cannot:
- no fingerprint is set up on it (`bioutil -c`: 0; macOS's own answer to a program that asks: "Biometry is not enrolled");
- its lid is closed, which covers the sensor, and the USB keyboard on it is another maker's.

So the key needs one of these. The rest of the steps are the same for both.
- KEY K, a USB security key, touched at each push. To buy. The lid stays closed, and no window has to appear.
- KEY T, this Mac's Touch ID: a fingerprint set up, and the lid open for each push, or an Apple keyboard with Touch ID.

## 1. Keep a copy

    cp ~/.ssh/config ~/.ssh/config.before-push-key

## 2. Make the key

KEY K. Apple's ssh does not talk to a USB key ("No FIDO SecurityKeyProvider specified", tried), so Homebrew's is used:

    brew install openssh
    /opt/homebrew/bin/ssh-keygen -t ed25519-sk -C push -f ~/.ssh/push_key

You see: a line asking you to touch the key, then a passphrase, asked twice. Leave it empty: the touch is the lock. Two
files are made, `push_key` and `push_key.pub`. If it says the key does not support this type, use `-t ecdsa-sk`.

KEY T. First set up a finger in System Settings, Touch ID. Then:

    sc_auth create-ctk-identity -l push -k p-256-ne -t bio
    sc_auth list-ctk-identities
    cd ~/.ssh && ssh-keygen -K -w /usr/lib/ssh-keychain.dylib

You see: the second line lists a key labeled `push`; the third writes two files (NOT CHECKED: their names, from memory
`id_ecdsa_sk_rk` and `.pub`). Leave a PIN or passphrase empty. Then name them as below:

    mv id_ecdsa_sk_rk push_key && mv id_ecdsa_sk_rk.pub push_key.pub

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

KEY T adds a line to it: `  SecurityKeyProvider /usr/lib/ssh-keychain.dylib`. KEY K must not keep the old `UseKeychain`
line, which Homebrew's ssh does not know. Then:

    /opt/homebrew/bin/ssh -T github.com        # KEY K
    ssh -T github.com                          # KEY T

You see: it waits for your touch, then GitHub greets you by name and says it gives no shell access. That is a pass.

## 5. Send pushes through it

    git config --global url."ssh://github.com/".pushInsteadOf "https://github.com/"
    git config --global core.sshCommand /opt/homebrew/bin/ssh        # KEY K alone

Fetches stay as they are. Check, in any clone: `git remote get-url --push origin` starts with `ssh://github.com/`,
and `git remote get-url origin` with `https://`.

## 6. One real push, twice

Tell the operator, which has a push waiting. The first time, do not touch: it must fail. The second time, touch: it must
go through. If the first goes through, stop: the old login is still in use.

NOT CHECKED, KEY T: whether Touch ID's window appears for a push from a role's session. The roles' tmux server is not in
the desktop's session (`launchctl managername`: Background there, Aqua on the desktop). macOS gave a program the same
answer in both, which says nothing against it. If no window appears the push fails, and you run it in your own terminal,
as the operator: `cd ~/work/mishmeret && MISHMERET_ROLE=mishmeret-operator CLAUDE_CODE_AGENT=mishmeret-operator git push
origin main`. KEY K has no window: the key blinks.

## 7. Only now, take the saved login away

What still reads GitHub after this: Girsa's fetches (its repository is private; Mishmeret's and Norm's are public and
need no login), Girsa's own push check, which asks `gh` whether the repository is private, and the operator's `gh` calls,
all of them reads. No launchd job of the three projects reads GitHub: Girsa's traffic job reads its web host.

a. On GitHub: Settings, Developer settings, Fine-grained tokens, Generate. Resource owner: the organization that owns
   Girsa's repository. Repository access: that repository alone. Permissions: Contents, Read-only; Metadata comes with
   it. Every such token also reads all public repositories. Its last day is a date for `expiring.py`.
b. Copy the token, then:

        gh auth logout --hostname github.com
        security delete-internet-password -s github.com
        pbpaste | gh auth login --hostname github.com --git-protocol https --with-token
        gh auth setup-git

   You see: the first says it logged out, and takes git's saved login with it; so the second may say the item could not
   be found, which is right. The last two say nothing.
c. Check: `gh auth status` shows the new token, `github_pat_...`. In Girsa's clone, `git fetch origin` passes.
d. Copy something else, so the token leaves the clipboard.

A role can now fetch with that login and cannot push with it (GitHub's rule for a read-only token; not tried here).
gh's manual warns that such a token can behave oddly in `gh`; the operator's calls are plain reads.

## The way back

    git config --global --unset url."ssh://github.com/".pushInsteadOf
    git config --global --unset core.sshCommand
    cp ~/.ssh/config.before-push-key ~/.ssh/config
    gh auth login --hostname github.com --git-protocol https --web
    gh auth setup-git

Then delete the key on GitHub (Settings, SSH and GPG keys), and the token.

## What was checked, and how

- READ on this Mac: the manual pages of sc_auth, ssh-keychain, ssh-keygen, ssh_config and security; gh's own help; and
  GitHub's pages on fine-grained tokens and hardware keys.
- TRIED: the address rewriting of step 5, on a scratch repository; `gh repo view` with the `ssh://github.com/`
  address, which Girsa's push check will now hand it (it answers); step 4's lines, as ssh reads them (`ssh -G`); Apple's ssh with no USB key support; a key that asks at each
  use, on a scratch server (protect-the-thing-2026-12-22.md).
- NOT TRIED: either key, GitHub's side, and every line that changes something. They are the reviewer's.
