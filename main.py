from telegram.ext import Updater, CommandHandler, CallbackQueryHandler, MessageHandler, Filters, ConversationHandler
from database import Database
from register import check
from messages import message_handler
from inlines import inline_handler
import globals
from geolocation import location_name

TOKEN = "TOKEN"
ADMIN_ID=000000000

db = Database("db-evos.db")


def start_handler(update, context):
    context.user_data.clear()
    check(update, context)


def contact_handler(update, context):
    message = update.message.contact.phone_number
    user = update.message.from_user
    db.update_user_data(user.id, "phone_number",message)
    check(update,context)

def location_handler(update,context):
    db_user=db.get_user_by_chat_id(update.message.from_user.id)
    location=update.message.location
    latitude=location.latitude
    longitude=location.longitude
    address=location_name(latitude,longitude)
    payment_type=context.user_data.get('payment_type',None)
    db.update_location(address,db_user['chat_id'])
    db.create_order(db_user['id'],context.user_data.get('carts',{}),payment_type,location)
    check(update,context)
    print(address)

    if context.user_data.get('carts'):
        carts=context.user_data.get('carts')
        text='\n'
        lang_code=globals.LANGUAGE_CODE[db_user['lang_id']]
        total_price=0
        for cart,val in carts.items():
            product=db.get_product_for_cart(int(cart))
            text+=f"{val} x {product[f'cat_name_{lang_code}']} {product[f'name_{lang_code}']}\n"
            total_price+=product['price']*val

        text+=f"\n{globals.ALL[db_user['lang_id']]}: {total_price} {globals.SUM[db_user['lang_id']]}"

        context.bot.send_message(
            chat_id=ADMIN_ID,
            text=f"<b>Yangi buyurtma:</b>\n\n"
                 f"<b>Ism-familiya:</b> {db_user['first_name']} {db_user['last_name']}\n"
                 f"<b>Telefon raqam</b> {db_user['phone_number']}\n\n"
                 f"<b>Buyurtma:</b>\n"
                 f"{text}",
            parse_mode="HTML"
            )

def main():
    updater = Updater(TOKEN)
    dispatcher = updater.dispatcher

    dispatcher.add_handler(CommandHandler('start', start_handler))
    dispatcher.add_handler(MessageHandler(Filters.text, message_handler))
    dispatcher.add_handler(MessageHandler(Filters.contact, contact_handler))
    dispatcher.add_handler(MessageHandler(Filters.location,location_handler))
    dispatcher.add_handler(CallbackQueryHandler(inline_handler))

    updater.start_polling()
    updater.idle()


if __name__ == '__main__':
    main()
