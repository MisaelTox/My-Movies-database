import statistics
import random
from storage import movie_storage_sql as storage
import requests
import os

OMDB_API_KEY = "f900966f"


def main_menu():
    """ Function that runs the movie database menu."""
    print("********** My Movies Database **********")
    print("Menu:\n0. Exit \n1. List Movies\n2. Add movie\n"
          "3. Delete movie\n4. Update movie\n5. Stats\n"
          "6. Random movie\n7. Search movie\n8. Movies sorted by rating\n9. Generate website\n")
    choice = input("Enter choice (0-9): ").strip()
    if not choice.isdigit() or int(choice) not in range(10):
        print("\nInvalid choice. Please enter a number from 0 to 8.\n")
        return None
    return int(choice)


def total_movies():
    """Shows the total movies in database."""
    movies = storage.list_movies()
    print(f"\n{len(movies)} movies in total\n")
    for title, info in movies.items():
        print(f"\n{title} ({info['year']}): {info['rating']}\n")


def add_movie():
    """Add a new movie using OMDb API."""
    title_input = input("Enter the movie title: ").strip()
    if title_input == "":
        print("Enter a valid name.")
        return

    url = f"http://www.omdbapi.com/?t={title_input}&apikey={OMDB_API_KEY}"
    try:
        response = requests.get(url)
        data = response.json()
    except requests.exceptions.RequestException:
        print("Error connecting to OMDb API.")
        return

    if data.get("Response") == "False":
        print("Movie not found in OMDb.")
        return

    title = data.get("Title")
    year = int(data.get("Year", 0))
    try:
        rating = float(data.get("imdbRating", 0))
    except ValueError:
        rating = 0
    poster_url = data.get("Poster", "")

    storage.add_movie(title, year, rating, poster_url)
    print(f"\nMovie '{title}' successfully added.\n")


def delete_movie():
    """Delete a movie from the database"""
    movies = storage.list_movies()
    while True:
        user_delete = input("Write the movie you want to delete (or 0 to cancel): ").strip().lower()
        if user_delete == "0":
            print("Deletion cancelled")
            break
        if user_delete == "":
            print("Enter a valid name.")
            continue
        if user_delete not in movies:
            print("The movie doesn't exist in the database")
            continue
        storage.delete_movie(user_delete)
        print(f"\nMovie '{user_delete}' has been deleted.\n")
        break


def update_movie():
    user_update = input("Write the movie you want to update: ").lower()
    movies = storage.list_movies()
    if user_update == "":
        print("Enter a valid name.")
        return
    if user_update not in movies:
        print("The movie doesn't exist in the database")
        return
    while True:
        try:
            rating = float(input("Enter the new rating: "))
            if rating < 0 or rating > 10:
                print("Enter a number between 0 and 10.")
                continue
            storage.update_movie(user_update, rating)
            print(f"\nThe rating for {user_update} has been updated.\n")
            break
        except ValueError:
            print("Please enter a valid number")


def avg_movies():
    movies = storage.list_movies()
    ratings = []
    for info in movies.values():
        ratings.append(float(info["rating"]))
    average_movies = sum(ratings) / len(ratings)
    median = statistics.median(ratings)
    max_rating = max(ratings)
    min_rating = min(ratings)
    for title, info in movies.items():
        if float(info["rating"]) == max_rating:
            best_movie = title
        if float(info["rating"]) == min_rating:
            worst_movie = title
    print(f"\nAverage rating: {average_movies:.1f}")
    print(f"Median rating: {median:.1f}")
    print(f"The best movie: {best_movie} ({max_rating:.1f})")
    print(f"The worst movie: {worst_movie} ({min_rating:.1f})\n")


def random_movie():
    movies = storage.list_movies()
    rand_movie = random.choice(list(movies))
    print(f"\nRandom movie: {rand_movie}"
          f"(Year: {movies[rand_movie]['year']}, "
          f"Rating: {movies[rand_movie]['rating']})\n")


def search_movie():
    movies = storage.list_movies()
    while True:
        user_search = input("Enter part of the movie name: ").strip().lower()
        if user_search == "":
            print("Enter a valid name.")
            continue
        movie_found = False
        for word in movies:
            if user_search in word.lower():
                print(f"{word} (Year: {movies[word]['year']}, "
                      f"Rating: {movies[word]['rating']})")
                movie_found = True
        if not movie_found:
            print("\nNo matches found\n")
        break


def sorted_movies():
    movies = storage.list_movies()

    def get_rating(movie):
        return float(movie[1]['rating'])

    srtd_movies = sorted(movies.items(), key=get_rating, reverse=True)
    for movie, data in srtd_movies:
        print(f"\n{movie} (Year: {data['year']}, Rating: {data['rating']})\n")


def generate_website():
    """ Charge data """
    movies = storage.list_movies()
    if not movies:
        print("No movies to generate website,")
        return

    """Read template"""
    template_path = os.path.join("static", "index_template.html")
    with open(template_path, "r", encoding="utf-8") as f:
        template = f.read()

    """Make HTML for each movie"""
    movie_grid = ""
    for title, info in movies.items():
        movie_grid += f"""
        <div class="movie-item">
            <img src="{info.get('poster_url', '')}" alt="{title}">
            <h3>{title}</h3>
            <p>Year: {info.get('year', '')}</p>
            <p>Rating: {info.get('rating', '')}</p>
        </div>
        """
    website_html = template.replace("__TEMPLATE_TITLE__", "Movieland")
    website_html = website_html.replace("__TEMPLATE_MOVIE_GRID__", movie_grid)

    """Save HTML"""
    output_path = os.path.join("static", "index.html")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(website_html)

    print("Website was generated successfully.")


def main():
    while True:
        # Main loop
        user_choice = main_menu()
        if user_choice is None:
            continue
        if user_choice == 0:
            print("\nBye!\n")
            break
        if user_choice == 1:
            total_movies()
        elif user_choice == 2:
            add_movie()
        elif user_choice == 3:
            delete_movie()
        elif user_choice == 4:
            update_movie()
        elif user_choice == 5:
            avg_movies()
        elif user_choice == 6:
            random_movie()
        elif user_choice == 7:
            search_movie()
        elif user_choice == 8:
            sorted_movies()
        elif user_choice == 9:
            generate_website()
        else:
            print("\nInvalid choice.\n")
        input("\nPress Enter to continue\n")


if __name__ == "__main__":
    main()
