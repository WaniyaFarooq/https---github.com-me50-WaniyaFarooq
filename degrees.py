import csv
import sys

from util import Node, StackFrontier, QueueFrontier  # Helper classes for search (from another file util.py)

# Maps names (like "Ali") to a set of person_ids
names = {}

# Maps person_id → { name, birth year, movies (set of movie_ids) }
people = {}

# Maps movie_id → { title, year, stars (set of person_ids) }
movies = {}


def load_data(directory):
    """
    Load data from CSV files into memory (people.csv, movies.csv, stars.csv).
    """
    # ---- Load people.csv ----
    with open(f"{directory}/people.csv", encoding="utf-8") as f:
        reader = csv.DictReader(f)  # Read CSV rows as dictionaries
        for row in reader:
            # Save each person in dictionary "people"
            people[row["id"]] = {
                "name": row["name"],
                "birth": row["birth"],
                "movies": set()   # Will fill later with their movies
            }
            # Store lowercase name → person_id mapping
            if row["name"].lower() not in names:
                names[row["name"].lower()] = {row["id"]}
            else:
                names[row["name"].lower()].add(row["id"])

    # ---- Load movies.csv ----
    with open(f"{directory}/movies.csv", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Save each movie in dictionary "movies"
            movies[row["id"]] = {
                "title": row["title"],
                "year": row["year"],
                "stars": set()   # Will fill later with people who starred
            }

    # ---- Load stars.csv (links people ↔ movies) ----
    with open(f"{directory}/stars.csv", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                # Add this movie to the person's movies set
                people[row["person_id"]]["movies"].add(row["movie_id"])
                # Add this person to the movie's stars set
                movies[row["movie_id"]]["stars"].add(row["person_id"])
            except KeyError:
                # In case some IDs are missing, just skip
                pass


def main():
    # Check arguments: python degrees.py [directory]
    if len(sys.argv) > 2:
        sys.exit("Usage: python degrees.py [directory]")
    directory = sys.argv[1] if len(sys.argv) == 2 else "large"

    # Load all CSV data into memory
    print("Loading data...")
    load_data(directory)
    print("Data loaded.")

    # Get source person from user
    source = person_id_for_name(input("Name: "))
    if source is None:
        sys.exit("Person not found.")

    # Get target person from user
    target = person_id_for_name(input("Name: "))
    if target is None:
        sys.exit("Person not found.")

    # Find shortest connection between source and target
    path = shortest_path(source, target)

    # Print result
    if path is None:
        print("Not connected.")
    else:
        degrees = len(path)  # Number of steps (degrees of separation)
        print(f"{degrees} degrees of separation.")
        path = [(None, source)] + path
        for i in range(degrees):
            person1 = people[path[i][1]]["name"]
            person2 = people[path[i + 1][1]]["name"]
            movie = movies[path[i + 1][0]]["title"]
            print(f"{i + 1}: {person1} and {person2} starred in {movie}")


def shortest_path(source, target):
    """
    BFS se shortest path nikalta hai
    Return: list of (movie_id, person_id) pairs
    """

    # Starting node
    start = Node(state=source, parent=None, action=None)

    # Frontier ko queue banate hain (BFS)
    frontier = QueueFrontier()
    frontier.add(start)

    # Explored set (jo hum dekh chuke hain)
    explored = set()

    while not frontier.empty():
        node = frontier.remove()

        # Agar target mil gaya
        if node.state == target:
            path = []
            while node.parent is not None:
                path.append((node.action, node.state))  # (movie_id, person_id)
                node = node.parent
            path.reverse()
            return path

        # Explore neighbors
        explored.add(node.state)
        for movie_id, person_id in neighbors_for_person(node.state):
            if not frontier.contains_state(person_id) and person_id not in explored:
                child = Node(state=person_id, parent=node, action=movie_id)
                frontier.add(child)

    return None  # Agar connection nahi mila



def person_id_for_name(name):
    """
    Given a name, return the person's ID.
    If multiple people have the same name, ask user which one.
    """
    person_ids = list(names.get(name.lower(), set()))
    if len(person_ids) == 0:
        return None
    elif len(person_ids) > 1:
        # If duplicate names exist
        print(f"Which '{name}'?")
        for person_id in person_ids:
            person = people[person_id]
            name = person["name"]
            birth = person["birth"]
            print(f"ID: {person_id}, Name: {name}, Birth: {birth}")
        try:
            person_id = input("Intended Person ID: ")
            if person_id in person_ids:
                return person_id
        except ValueError:
            pass
        return None
    else:
        return person_ids[0]


def neighbors_for_person(person_id):
    """
    Return (movie_id, person_id) pairs of people
    who starred with the given person.
    """
    movie_ids = people[person_id]["movies"]  # All movies this person acted in
    neighbors = set()
    for movie_id in movie_ids:
        for person_id in movies[movie_id]["stars"]:
            neighbors.add((movie_id, person_id))  # Pair (movie, co-star)
    return neighbors


if __name__ == "__main__":
    main()  # Run main function when script is executed
