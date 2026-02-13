# SplitSmart
#### VIDEO DEMO:  https://youtu.be/6uUmiYth4gU?si=KE8k21BLIgAPz0gz

### Concept
        SplitSmart makes group expense management and shared expenses management
    effortless. Create groups, add expenses with equal or custom splits, and see a clear, minimal set of payments to settle balances. Record payments to keep your group ledger accurate and keep the focus on collaborating — not calculating.

### Working Of the Web app
        Let's assume Alex and Bob share an apartment and also share the expenses for
    household and daily routine. Suppose ALEX brought the groceries for $100 while BOB paid the apartment rent of $200. Now ALEX have to pay $100 to BOB.

        Here they have to track daily expense like these manaually and potentially
    some times conflicts arise between them on who paid for what and who owes whom and how much.

    This App is just built for that!

        With this app Alex and Bob both can create an account on SPLITSMART and whenever one of them
    pays for something they update it in their group on the web app and SPLITSMART takes care of who is in debt of whom and who paid more and all that stuff.

        It also keeps a record of all expenses as well as suggests the payments to settle the debt and
    credit between each other.

        Referring to mentioned above example, SPLITSMART will show the ALEX that he has to pay $100 to
    BOB. He can either click I Paid Button in Suggested Payments Section Or pay for something else like Utility Bill to settle the debt.

### Distinctiveness and Complexity

        I believe that this software fulfills the distinctivenss and complexity requirement as it is
    different and unique from every other project in CS50W Course and its idea of solving a genuine problem makes it more realistic and unique from other projects in the Course.

        Every other project in the course refers to traditional apps and softwares that are already built
    by many as a personal or commercial projects like social apps, bidding platforms, mailing systems etc. 

        The Complexity of this app is much more than other projects in the course as 
    it took much more time and effort to build. Also the scale of this app is larger than other ones from views and urls to models and templates.

### Whats contained in each file

    main/models.py:
        It consists of 6 models which keep record of Users, Groups, Participants(of groups), Expense, ExpenseShare(of each user in a group), and Payments that are made by users to  each other to make a settlement.

    main/urls.py:
        It contains urls for each of the functionality of the app from creating a group, to creating, deleting expenses and making payments and joining and inviting other to groups.

    main/views.py:
        It contains views to register, login, and logout users along with views for index page, groups page, group page and other functiobalities like creating groups, expenses, delteing expenses, making settlements, and payments etc.

    main/static:
        It contains three folders
        1. assets
        2. css
        3. js

        assets contains logo and some other images.

        css contains styles.css file for the style of app.

        js cotains main.js which handles some frontend operations of the app.

    main/templates:
        It contains main folder which has all the templates of the app including login, register, joined_groups, group, layout, and index pages.

### How to run the application

    First of all run:

        python manage.py makemigrations

    then:

        python manage.py migrate

    and finally:

        python manage.py runserver