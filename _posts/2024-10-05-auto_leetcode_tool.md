---
layout: post
title: "Logging My LeetCode Progress Automatically"
date:   2024-10-05
published: false   # unpublished 2026-12-06: the linked repo (yutsang/leetcode) no longer exists
tags: [webparsing]
comments: true
author: yutsang
---

**`autoleetcode`** is a small Python script I wrote so I could stop copying LeetCode submissions into a study log by hand.

## What is `autoleetcode`?

It uses Selenium to sign in to LeetCode, reads your submission history and writes it into a Markdown table that works as a study log.

### Key Features

- **Login:** signs in to LeetCode through your GitHub account.
- **Submissions:** records each submission's question title, date and status.
- **Markdown report:** writes a summary file you can drop into a blog or portfolio.

## How to Use `autoleetcode`

1. **Clone the Repository:**
   Get the code from GitHub:
   ```bash
   git clone https://github.com/yutsang/leetcode.git
   ```

2. **Install Dependencies:**
    You need Python and these libraries:
    ```bash
    pip install pandas selenium beautifulsoup4 tqdm
    ```

3. **Configuration:**
    Create `config.cfg` with the path to ChromeDriver and your GitHub username and password. The file holds the password in plain text, so keep it out of git by adding it to `.gitignore`:
    
    ```bash
    [Settings]
    driverpath = path_to_chromedriver

    [Credentials]
    username = your_github_username
    password = your_github_password
    ```

4. **Run the Script:**
    Start the script:
    ```bash
    python autoleetcode.py
    ```

5. **View Your Progress**

    When the script finishes, open the generated `README.md`. It lists every submission you have made.

    **Example Output**

    The table looks like this:

    | Question # | Finished Date | Title | Submission | Difficulty |
    |:---:|:---:|:---:|:---:|:---:|
    | 1 | 2024-10-01 | [Two Sum](https://leetcode.com/problems/two-sum/description/) | [Python](https://github.com/yutsang/leetcode/blob/main/submissions/1_two_sum.py) | Easy |
    | 2 | 2024-10-02 | [Add Two Numbers](https://leetcode.com/problems/add-two-numbers/description/) | [Python](https://github.com/yutsang/leetcode/blob/main/submissions/2_add_two_numbers.py) | Medium |

    The script rebuilds the table on every run. The columns are:

    - **Question #:** The number assigned to the question.
    - **Finished Date:** The date when you completed the submission.
    - **Title:** The title of the question with a direct link to its description on LeetCode.
    - **Submission:** A link to your solution code stored in your GitHub repository.
    - **Difficulty:** The difficulty level of the question (Easy, Medium, Hard).

## Bugs and questions

Open an issue on [GitHub](https://github.com/yutsang/leetcode/issues) if something breaks. The [usage guide](https://github.com/yutsang/leetcode/blob/main/autoleetcode.md) covers the options in more detail.