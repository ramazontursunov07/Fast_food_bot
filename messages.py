import methods
from register import check, check_data_decorator
from database import Database
import globals
from telegram import KeyboardButton, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup


db = Database("db-evos.db")


@check_data_decorator
def message_handler(update, context):
    message = update.message.text
    user = update.message.from_user
    location=update.message.location
    state = context.user_data.get("state", 0)
    db_user = db.get_user_by_chat_id(user.id)
    if state == 0:
        check(update, context)

    elif state == 1:
        if not db_user["lang_id"]:

            if message == globals.BTN_LANG_UZ:
                db.update_user_data(user.id, "lang_id", 1)
                check(update, context)

            elif message == globals.BTN_LANG_RU:
                db.update_user_data(user.id, "lang_id", 2)
                check(update, context)

            else:
                update.message.reply_text(
                    text=globals.TEXT_LANG_WARNING
                )

        elif not db_user["first_name"]:
            db.update_user_data(user.id, "first_name", message)
            check(update, context)

        elif not db_user["last_name"]:
            db.update_user_data(user.id, "last_name", message)
            buttons = [
                [KeyboardButton(text=globals.BTN_SEND_CONTACT[db_user['lang_id']], request_contact=True)]
            ]
            check(update, context)

        elif not db_user["phone_number"]:
            db.update_user_data(user.id, "phone_number", message)
            check(update, context)

        elif not db_user['location']:
            db.update_location(location,user.id)
            check(update,context)

        else:
            check(update, context)

################## lesson-2 ###################
    elif state == 2:
        if message == globals.BTN_ORDER[db_user['lang_id']]:
            categories = db.get_categories_by_parent()
# lesson-3 ###################
            buttons = methods.send_category_buttons(categories=categories, lang_id=db_user["lang_id"])
#############################################
            update.message.reply_text(
                text=globals.TEXT_ORDER[db_user['lang_id']],
                reply_markup=InlineKeyboardMarkup(
                    inline_keyboard=buttons,
                )
            )
        elif message==globals.BTN_MY_ORDERS[db_user['lang_id']]:
            if context.user_data.get('carts', {}):
                carts = context.user_data.get('carts')
                text = '\n'
                lang_code = globals.LANGUAGE_CODE[db_user['lang_id']]
                total_price = 0
                for cart, val in carts.items():
                    product = db.get_product_for_cart(int(cart))
                    text += f"{val} x {product[f'cat_name_{lang_code}']} {product[f'name_{lang_code}']}\n"
                    total_price += product['price'] * val
                text += f"\n{globals.ALL[db_user['lang_id']]}: {total_price} {globals.SUM[db_user['lang_id']]}"

                update.message.reply_text(
                    text=f"<b>Yangi buyurtma:</b>\n\n"
                         f"<b>Ism-familiya:</b> {db_user['first_name']} {db_user['last_name']}\n"
                         f"<b>Telefon raqam</b> {db_user['phone_number']}\n\n"
                         f"<b>Buyurtma:</b>\n"
                         f"{text}",
                    parse_mode="HTML"
                )
            else:
                update.message.reply_text(text=globals.NO_ZAKAZ[db_user['lang_id']])

        elif message==globals.BTN_EVOS_FAMILY[db_user['lang_id']]:
            update.message.reply_text(text=globals.ABOUT_COMPANY[db_user['lang_id']])

        elif message==globals.BTN_SETTINGS[db_user['lang_id']]:
            buttons=[
                [KeyboardButton(text=globals.BTN_LANG_UZ),KeyboardButton(text=globals.BTN_LANG_RU)]
            ]
            update.message.reply_text(
                text=globals.CHOOSE_LANG,
                reply_markup=ReplyKeyboardMarkup(
                    keyboard=buttons,
                    resize_keyboard=True
                )
            )
            context.user_data['state']=globals.STATES['settings']

        elif message==globals.BTN_COMMENTS[db_user['lang_id']]:
            message3=update.message.text
            update.message.reply_text(
                text=globals.TAKLIF_VA_ETIROZLAR[db_user['lang_id']]
            )
            if message3==globals.TAKLIF_VA_ETIROZLAR[db_user['lang_id']]:
                print(message3)
                update.message3.delete()
            else:
                message2=update.message.text
                db.insert_suggestion(db_user['chat_id'],message2)

    elif state==3:
        if message==globals.BTN_LANG_UZ:
            db.update_user_data(db_user['chat_id'],'lang_id',1)
            context.user_data['state']=globals.STATES['reg']
            check(update,context)

        elif message==globals.BTN_LANG_RU:
            db.update_user_data(db_user['chat_id'],'lang_id',2)
            context.user_data['state']=globals.STATES['reg']
            check(update,context)

        else:
            update.message.reply_text(
                text=globals.TEXT_LANG_WARNING
            )
#############################################
    else:
        update.message.reply_text("Salom")
