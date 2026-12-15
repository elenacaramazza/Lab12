from database.dao import DAO

lista_magazzini=DAO.get_all_magazzini()

for magazzino in lista_magazzini:
    print(magazzino)

lista_rotte=DAO.get_rotte_by_year(2000)

for rotta in lista_rotte:
    print(rotta)
