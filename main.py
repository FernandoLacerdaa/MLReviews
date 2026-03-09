from src.MLscrapper import MercadoLivreScrapper 

def pipeline():


    url = input("Insert meli product link: ")
    revs = int(input("Choose amount of reviews: "))


    clas  = MercadoLivreScrapper()

    df = clas.scrapper(url, revs)

    clas.filemanage(df)

    return True


if __name__ == "__main__":
    pipeline()