from django.urls import path
from . import views

urlpatterns = [
    path('',views.navbar_home,name='navbar_home'),
    path('nav_heading',views.nav_heading,name='nav_heading'),
    path('signup_froentend',views.signup_froentend,name='signup_froentend'),
    path('login/', views.login, name='login'),
    path('login_page/', views.login_page, name='login_page'),
    path('logout',views.logout,name='logout'),
    path("delete_purchase/", views.delete_purchase, name="delete_purchase"),

    # for admin navbar
    path('admin_navbar',views.admin_navbar,name='admin_navbar'),
    path('signup_backend',views.signup_backend,name='signup_backend'),

    # for notification
    path('user_navbar',views.user_navbar,name='user_navbar'),

    # add book
    path('add-book/', views.add_book, name='add_book'),
    path('new-collections/', views.new_collections, name='new_collections'),
    path('book_card_view',views.book_card_view,name='book_card_view'),

    # buy now
    path('book/<int:book_id>/', views.book_detail, name='book_detail'),
    path('submit_order/<int:book_id>/', views.submit_order, name='submit_order'),
    
    


    path('delete_user/<int:user_id>/', views.delete_user, name='delete_user'),


#    profile

    path('profile/', views.profile, name='profile'),
    path('change-password/', views.change_password, name='change_password'),
    path('manage_books/', views.manage_books, name='manage_books'),
    path('edit_book/<int:book_id>/', views.edit_book, name='edit_book'),
    path('delete_book/<int:book_id>/', views.delete_book, name='delete_book'),
    path('get_cart_count',views.get_cart_count,name='get_cart_count'),
    
    
 



    path('add_to_cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),  # Add item to cart
    path('cart/', views.cart_view, name='cart_view'),
    path('update_cart/', views.update_quantity, name='update_quantity'),
    path('remove_item/', views.remove_item, name='remove_item'),
    path('place_order/', views.place_order, name='place_order'),
    
    path('place_all_order/', views.place_all_order, name='place_all_order'),
    path('home_admin',views.home_admin,name='home_admin'),
   

    
    path('admin_purchase_history', views.admin_purchase_history, name='admin_purchase_history'),
  


     path('view_books', views.view_books, name='view_books'),  # Main page to list books
    path('search/', views.author_search, name='author_search'),

    path('chatbot-response/', views.chatbot_response, name='chatbot_response')



      


]