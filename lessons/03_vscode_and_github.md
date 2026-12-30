# 3. VS Code and GitHub

From now on you read and write programs. Two tools help: **VS Code** is the editor, and **GitHub** keeps your work and checks your exercises.

## 1. Install VS Code

1. Open [code.visualstudio.com](https://code.visualstudio.com/Download) and download the **.deb** file for Ubuntu.
2. Install it. If it asks about adding a Microsoft repository, choose **Yes**: then it updates with the rest of your system.

```bash
cd ~/Downloads
sudo apt install ./code_*.deb
```

Don't use the version from the App Center. It is a *snap*, and in its terminal, ROS programs with a window can crash.

## 2. Make your own copy on GitHub

1. Make a free account on [github.com](https://github.com).
2. Open [this repository](https://github.com/MohammadAlZyout/octagon-ros2-tutorials) and click **Use this template > Create a new repository**.
3. Name it `octagon-ros2-tutorials`, keep it **Public**, and click the green button. GitHub tests public repositories for free.

## 3. Download your copy

Write your own GitHub name in the last line:

```bash
sudo apt install -y git
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src
git clone https://github.com/<your-name>/octagon-ros2-tutorials.git
```

## 4. Open it in VS Code

```bash
cd ~/ros2_ws/src/octagon-ros2-tutorials
code .
```

The dot means "this folder". Always start VS Code like this, from a terminal: then it knows ROS 2.

- **Do you trust the authors?** Choose *Yes, I trust the authors*. It is your own copy.
- **Install the recommended extension?** Choose *Install*. That is the Python extension.

| Part | Open it with | Use it to |
|---|---|---|
| Explorer | Ctrl+Shift+E | Open, copy and rename files |
| Editor | Click a file | Read and write. **Ctrl+S saves.** A white dot on the tab means "not saved" |
| Terminal | Ctrl+` | Run your programs. The **+** opens one more, and the split button puts two side by side |
| Source Control | Ctrl+Shift+G | Send your work to GitHub |

## 5. Send in your first change

Once on each computer, tell Git who you are. Everyone can see this in a public repository. To hide your email address, use the
`noreply` address from GitHub's [email settings](https://github.com/settings/emails).

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```

Now make a file and send it in:

1. In the Explorer, click **New File** and name it `my_notes.md`. Write one sentence in it, and save.
2. Open Source Control. Your file is listed there, with a **U**: Git does not know it yet.
3. Write a short message, for example `Add my notes`, and click **Commit**. If it asks to stage all changes, choose **Yes**.
4. Click **Sync Changes**. The first time, VS Code asks you to sign in to GitHub: choose **Allow**, and follow the browser.

The same in a terminal:

```bash
git add .
git commit -m "Add my notes"
git push
```

**Commit** saves a step on your computer. **Push** (or Sync) sends it to GitHub.

## 6. See your score

Open your copy on GitHub, choose the **Actions** tab, and click the newest run. After a few minutes it shows every exercise. Now they all say
`not started`. You change that in the next lesson.

Next: [your first publisher](04_publisher.md).
