    from flask import Flask, render_template, request
    import sqlite3, random
    import requests
    from bs4 import BeautifulSoup  
    import re 


    API_KEY = "c43619c99f4bd3c4b1d531df142d74876a15ab5a" # api key 
    BASE_URL = "https://comicvine.gamespot.com/api" # url to search with api 

    app = Flask(__name__)


    def add_bulma_classes(html):
        if not html:
            return ""
        soup = BeautifulSoup(html, "html.parser")

        # Map tags to Bulma classes
        tag_class_map = {
            "h1": ["title", "is-2"],
            "h2": ["title", "is-3"],
            "h3": ["title", "is-4"],
            "p": ["content", ""],
            "ul": ["list", "is-disc"],
            "ol": ["list", "is-decimal"]
        }

        for tag, classes in tag_class_map.items():
            for el in soup.find_all(tag):
                el["class"] = el.get("class", []) + classes

        return str(soup)

    # Register the filter
    app.jinja_env.filters["bulmafy"] = add_bulma_classes

    @app.route("/", methods = ["Get", "POST"])
    def comics_func():

        search = request.form.get("comic_name") # pulls through information from search bar on template 

        conn = sqlite3.connect("comic books.db") 
        cursorObj = conn.cursor()
        
        if request.method == "POST":
            comics = []
            # if search isn't empty excutes the following 
            if search:
                cursorObj.execute("SELECT comic_name, issue_description, issue_title, writer, penciler FROM Marvel_Comics WHERE comic_name LIKE ?", ('%' + search + '%',)) # searches user request with sql
                place = cursorObj.fetchall() # holds info 
                comics.extend(place) #adds all comics to list 
                cursorObj.execute("SELECT comic_name, Issue_link, issue_title, Writer, pencilers FROM Complete_DC_Comic_Books WHERE comic_name LIKE ?", ('%' + search + '%',)) # searches user request with sql 
                place = cursorObj.fetchall() 
                comics.extend(place) 
            else:
                cursorObj.execute("SELECT comic_name, issue_description, issue_title, writer, penciler FROM Marvel_Comics") # searches user request with sql
                place = cursorObj.fetchall() 
                comics.extend(place) 
                cursorObj.execute("SELECT comic_name, Issue_link, issue_title, Writer, pencilers FROM Complete_DC_Comic_Books") # searches user request with sql
                place = cursorObj.fetchall() 
                comics.extend(place) 
            
            random.shuffle(comics) # shuffles comics so dc and marvel comics show up at top of page 
            return render_template("comic website template.html", comics=comics)
        else:    
            return render_template("comic website template.html")


    @app.route("/favourites", methods = ["Get", "POST"])
    def favourites():

        favourites_mar = ["Punisher Max", "Ultimate Spider-Man (2000 - 2009)", "Daredevil: The Man Without Fear (1993)"]
        favourites_dc = ["Long haloween", "Dark Victory", "The dark knight returns"]


        random.shuffle(favourites_dc) # shuffles order so its different each time 
        random.shuffle(favourites_mar) # shuffles order so its different each time 
        
        conn = sqlite3.connect("comic books.db")
        cursorObj = conn.cursor()
        comics = []
        for i in favourites_mar:
            cursorObj.execute("SELECT comic_name, issue_description, issue_title, writer, penciler FROM Marvel_Comics WHERE comic_name LIKE ?", ('%' + i + '%',))
            place = cursorObj.fetchall()
            comics.extend(place)
        for i in favourites_dc:
            cursorObj.execute("SELECT comic_name, Issue_link, issue_title, writer, pencilers FROM Complete_DC_Comic_Books WHERE comic_name LIKE ? ", ('%' + i + '%',))
            place = cursorObj.fetchall()
            comics.extend(place)
        
        return render_template("my_favourites_template", comics=comics)

    @app.route("/Charactersearch", methods = ["Get", "POST"])
    def charactersearch():
        search = request.form.get("character_search")

        url = f"{BASE_URL}/search/"
        params = {
                    "api_key": API_KEY,
                    "format": "json",
                    "resources" : "character",
                    "field_list": "aliases,deck,image,name,description",
                    "query" : search
                }
        headers = {
                    "User-Agent": "ComicApp/1.0"  # Required by Comic Vine
                }
        response = requests.get(url, params=params, headers=headers)
        # print(response.json())    

        
        
        if search:
            name = response.json()["results"][0]["name"]
            aliases = response.json()["results"][0]["aliases"]
            character_info = response.json()["results"][0]["deck"]
            image =   response.json()["results"][0]["image"]["medium_url"]
            description = response.json()["results"][0]["description"]
            description = add_bulma_classes(description)
            #return response.json()
            
            return render_template("character_search_template.html", character_info = character_info, aliases = aliases, name = name, image = image, description = description)
        else:
            character_info = "no character selected"
            return render_template("character_search_template.html")
        

        

    if __name__ == "__main__":
        app.debug = True
        app.run()