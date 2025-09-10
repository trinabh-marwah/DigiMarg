import uuid
import csv
import os


def main():
    clear_screen()
    print("=== Welcome to DigiMarg ===\n\n")

    print("1. Login/ 2. Sign-up")
    logQuery = int(input("(1/2)-> "))

    userData = None
    if logQuery == 1:
        userData = login()
    elif logQuery == 2:
        signup()
    else:
        print("Invalid option.")

    # userData: [username, password, Name, age, score]
    username = userData[0]
    score = int(userData[4])
    badge = get_badge(score)
    while True:
        clear_screen()
        print(f"Welcome, {userData[2]}! Your score: {score} | Badge: {badge}\n")
        print("Main Menu:")
        print("1. Create Post")
        print("2. View Posts")
        print("3. Logout")
        menu_choice = input("(1/2/3)-> ")
        if menu_choice == "1":
            create_post(username)
        elif menu_choice == "2":
            view_posts(username)
        elif menu_choice == "3":
            print("Logging out...")
            break
        else:
            print("Invalid option. Try again.")
            input("Press Enter to continue...")

def get_badge(score):
    if score >= 100:
        return "Guru"
    elif score >= 50:
        return "Mentor"
    elif score >= 10:
        return "Helper"
    else:
        return "Newbie"

def login():
    clear_screen()
    print("Welcome Back!")
    while True: 
        username = input("Enter Username: ")
        password = input("Enter Password: ")

        with open("app/users.csv", "r") as f:
            f_reader = csv.reader(f)
            header = next(f_reader, None)
            found = False
            for rec in f_reader:
                if rec[0] == username and rec[1] == password:
                    # Ensure score field exists
                    if len(rec) < 5:
                        rec.append('0')
                    print(f"Welcome, {rec[2]}")
                    found = True
                    return rec
            if found:
                break
            else:
                print("INVALID CREDENTIALS. Try again.")

def signup():
    clear_screen()
    print("Let's get started! ")
    Name = input("Enter your name: ")
    age = int(input("Enter your age: "))
    while True:
        username = input("Create a username: ")
        with open("app/users.csv", "r") as f:
            f_reader = csv.reader(f)
            next(f_reader, None)  # skip header
            exists = False
            for rec in f_reader:
                if rec[0] == username:
                    print("Username already exists. Try again. ")
                    exists = True
                    break
            if not exists:
                break

    while True:
        password1 = input("Create a password: ")
        password2 = input("Re-Enter your password: ")
        if password1 == password2:
            break
        else:
            print("Passwords do not match. Try again. ")

    # Check if users.csv exists and has header, if not write header
    file_exists = os.path.exists("app/users.csv")
    write_header = False
    if not file_exists or os.stat("app/users.csv").st_size == 0:
        write_header = True

    with open("app/users.csv", "a", newline='') as f:
        f_writer = csv.writer(f)
        if write_header:
            f_writer.writerow(["username", "password", "name", "age", "score"])
        data = [username, password1, Name, age, 0]
        f_writer.writerow(data)
    
    login()
def create_post(user):
    clear_screen()
    print("=== Create a New Post ===\n")
    text = input("Describe your problem: ").strip()
    if not text:
        print("Post cannot be empty.")
        input("Press Enter to continue...")
        return
    category = input("Enter category for your post: ").strip()
    anon_choice = input("Do you want to post anonymously? (y/n): ").strip().lower()
    if anon_choice == 'y':
        post_user = "Anonymous"
    else:
        post_user = user
    post_id = str(uuid.uuid4())
    file_exists = os.path.exists("app/posts.csv")
    with open("app/posts.csv", "a", newline='') as f:
        writer = csv.writer(f)
        if not file_exists or os.stat("app/posts.csv").st_size == 0:
            writer.writerow(["post_id", "username", "text", "category"])
        writer.writerow([post_id, post_user, text, category])
    print("Post created successfully!")
    input("Press Enter to return to menu...")


def view_posts(user):
    clear_screen()
    print("=== View Posts ===\n")
    posts = []
    if not os.path.exists("app/posts.csv"):
        print("No posts available.")
        input("Press Enter to return to menu...")
        return
    with open("app/posts.csv", "r") as f:
        reader = csv.DictReader(f)
        for row in reader:
            posts.append(row)
    if not posts:
        print("No posts available.")
        input("Press Enter to return to menu...")
        return

    # Display posts in reverse order (most recent first)
    sorted_posts = posts[::-1]

    while True:
        clear_screen()
        print("=== Posts List ===\n")
        for idx, post in enumerate(sorted_posts, start=1):
            print(f"{idx}. User: {post['username']} | Category: {post['category']}\n   Text: {post['text']}\n{'-'*30}")
        print("0. Return to Main Menu")
        sel = input("Select a post number to view details or 0 to return: ").strip()
        if not sel.isdigit():
            print("Invalid input. Please enter a number.")
            input("Press Enter to continue...")
            continue
        sel_num = int(sel)
        if sel_num == 0:
            return
        if sel_num < 1 or sel_num > len(sorted_posts):
            print("Invalid post number.")
            input("Press Enter to continue...")
            continue
        post = sorted_posts[sel_num - 1]
        while True:
            clear_screen()
            print(f"=== Post Details ===\n")
            print(f"User: {post['username']} | Category: {post['category']}\nText: {post['text']}\n")
            print("--- Comments ---")
            comments = []
            if os.path.exists("app/comments.csv"):
                with open("app/comments.csv", "r") as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        if row['post_id'] == post['post_id']:
                            comments.append(row)
            if not comments:
                print("No comments yet.")
            else:
                for idx_c, c in enumerate(comments, start=1):
                    print(f"{idx_c}. User: {c['username']} | Score: {c['score']}\n{c['text']}\n{'-'*20}")
            print("\nOptions:")
            print("1. Add Comment")
            print("2. Vote on Comment")
            print("3. Return to Posts")
            opt = input("(1/2/3)-> ").strip()
            if opt == "1":
                add_comment(user, post['post_id'])
            elif opt == "2":
                if not comments:
                    print("No comments to vote on.")
                    input("Press Enter to return...")
                    continue
                while True:
                    print("\nSelect a comment number to vote on or 0 to cancel:")
                    for idx_c, c in enumerate(comments, start=1):
                        print(f"{idx_c}. User: {c['username']} | Score: {c['score']}\n{c['text']}\n{'-'*20}")
                    sel_comment = input("Enter comment number: ").strip()
                    if not sel_comment.isdigit():
                        print("Invalid input. Please enter a number.")
                        continue
                    sel_comment_num = int(sel_comment)
                    if sel_comment_num == 0:
                        break
                    if sel_comment_num < 1 or sel_comment_num > len(comments):
                        print("Invalid comment number.")
                        continue
                    selected_comment = comments[sel_comment_num - 1]
                    vote = input("Enter '+' to upvote, '-' to downvote: ").strip()
                    if vote not in ['+', '-']:
                        print("Invalid vote action.")
                        continue
                    vote_comment(selected_comment['comment_id'], 'up' if vote == '+' else 'down')
                    break
            else:
                break


def add_comment(user, post_id):
    clear_screen()
    print("=== Add Comment ===\n")
    text = input("Enter your comment: ").strip()
    if not text:
        print("Comment cannot be empty.")
        input("Press Enter to continue...")
        return
    comment_id = str(uuid.uuid4())
    file_exists = os.path.exists("app/comments.csv")
    with open("app/comments.csv", "a", newline='') as f:
        writer = csv.writer(f)
        if not file_exists or os.stat("app/comments.csv").st_size == 0:
            writer.writerow(["comment_id", "post_id", "username", "text", "score"])
        writer.writerow([comment_id, post_id, user, text, 0])
    print("Comment added successfully!")
    input("Press Enter to return...")


def vote_comment(comment_id, action):
    # action: 'up' or 'down'
    comments = []
    changed = False
    removed = False
    file_path = "app/comments.csv"
    if not os.path.exists(file_path):
        print("No comments file found.")
        input("Press Enter to continue...")
        return
    comment_author = None
    with open(file_path, "r", newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row['comment_id'] == comment_id:
                score = int(row['score'])
                if action == 'up':
                    score += 1
                elif action == 'down':
                    score -= 1
                row['score'] = str(score)
                changed = True
                comment_author = row['username']
                if score < -3:
                    removed = True
                    continue  # skip adding this comment
            comments.append(row)
    if not changed:
        print("Comment not found.")
        input("Press Enter to continue...")
        return
    with open(file_path, "w", newline='') as f:
        fieldnames = ["comment_id", "post_id", "username", "text", "score"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in comments:
            writer.writerow(row)
    if comment_author:
        update_user_score(comment_author, action)
    if removed:
        print("Comment removed due to low score.")
    else:
        print("Vote registered.")
    input("Press Enter to return...")

def update_user_score(username, action):
    users_file = "app/users.csv"
    if not os.path.exists(users_file):
        return
    users = []
    changed = False
    with open(users_file, "r", newline='') as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        for row in reader:
            if row['username'] == username:
                score = int(row.get('score', '0'))
                if action == 'up':
                    score += 1
                elif action == 'down':
                    score = max(0, score - 1)
                row['score'] = str(score)
                changed = True
            users.append(row)
    if changed:
        with open(users_file, "w", newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for row in users:
                writer.writerow(row)

################################################
def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

main()