from fastapi import FastAPI, UploadFile, File, HTTPException

from bs4 import BeautifulSoup

app = FastAPI()

courses = {}

@app.get("/")
def home():
    return {"message": "Sahra's Course Registration API"}

#data  ingestion pipeline
@app.post("/api/v1/admin/catalog/import")
async def get_catalog(file: UploadFile = File(...)): #multipart/form-data
    
    file_data = await file.read()

    soup = BeautifulSoup(file_data, "html.parser")

    """
knowing the structure 
<table>
    <tr> -> rows
        <th></th> -> columns
    </tr>
    """

    table = soup.find("table")
    if not table: 
        raise HTTPException(
            status_code=400, 
            detail = "Bad Request"
        )

    rows = table.find_all("tr")

    for r in rows[1:]: #to avoid the header and start at the second row
        columns = r.find_all("td")

        def c(columns, i):
            return columns[i].get_text(strip=True) if i < len(columns) else ""
        
        course_code = c(columns, 0)
        title = c(columns, 1)
        credits_str = c(columns, 2)
        prerequisites = c(columns, 3)
        cross_listed = c(columns, 4)

        credits = int(credits_str) if credits_str else 0

        final_ccode = course_code.replace(" ", "").upper() #to get rid of the spaces

        courses[final_ccode] = {
            "course_code": course_code,
            "title": title,
            "credits": credits,
            "prerequisites": prerequisites,
            "cross_listed": cross_listed
        }

    return {"message": "Catalog found"}


#verification contract
@app.get("/api/v1/catalog/courses/{course_code}")
def get_course(course_code: str):

    final_ccode = course_code.replace(" ", "").upper() #showing again so it remains consistent

    final_courses = courses.get(final_ccode)

    if not final_courses:
        raise HTTPException(
            status_code=404,
            detail= "Not Found"
        )
    
    return final_courses 