from brevo import Brevo
from brevo.transactional_emails import (
    SendTransacEmailRequestSender,
    SendTransacEmailRequestToItem,
)
import cloudscraper
import logging
from logging.handlers import RotatingFileHandler

BREVO_API_KEY = "<API_KEY>"
SENDER_EMAIL = "<SENDER_EMAIL>"
RECEIVER_EMAIL = "<RECEIVER_EMAIL>"
RECEIVER_NAME = "<RECEIVER_NAME>"

logging.basicConfig(
        handlers=[RotatingFileHandler('/root/OdeonLogger.log', maxBytes=100000, backupCount=2)],
        level=logging.DEBUG,
        format="%(asctime)s,%(msecs)03d %(name)s %(levelname)s %(message)s",
        datefmt='%Y-%m-%dT%H:%M:%S')

def sendEmail(unseen_movie_type):
    client = Brevo(api_key=BREVO_API_KEY)
    if(unseen_movie_type == "scream_unseen"):
        formatted_movie_type = "Scream Unseen"
    else:
        formatted_movie_type = "Screen Unseen"

    result = client.transactional_emails.send_transac_email(
        subject=f"New {formatted_movie_type} out",
        html_content=f"<html><body><p>Hello,</p><p>New {formatted_movie_type} movie out, check the website.</p></body></html>",
        sender=SendTransacEmailRequestSender(
            name="OdeonEmailer",
            email=SENDER_EMAIL,
        ),
        to=[
            SendTransacEmailRequestToItem(
                email=RECEIVER_EMAIL,
                name=RECEIVER_NAME,
            )
        ],
    )

    logging.info("Email sent. Message ID: %s", result.message_id)

def scrapeData(unseen_movie_type, scraper):
    if(unseen_movie_type == 'scream_unseen'):
        url = "https://www.odeon.co.uk/special-screenings/scream-unseen/"
        unseen_text_file = '/root/scream_unseen_page_data'
    else:
        url = 'https://www.odeon.co.uk/special-screenings/screen-unseen/'
        unseen_text_file = '/root/screen_unseen_page_data'

    raw_text = scraper.get(url).text
    central_page_start_index = raw_text.index('window.pageData')
    central_page_end_index = raw_text.index('];', central_page_start_index) # There are other '];' so we want to get the one that's actually in the correct section
    page_data_only = raw_text[central_page_start_index:central_page_end_index] # Only save the section of the page that is in the centre of the raw HTML.

    send_email = False
    if('KEEP AN EYE ON' not in page_data_only.upper() and page_data_only.strip() != ""):
        # Currently doing it in a bit of a dumb way, just looking to see if the shared string "Keep an eye on" isn't on the page
        # Probably will look to extract the date soon
        try:
            with open(unseen_text_file, 'r') as unseen_page_data:
                if(unseen_page_data.read() != page_data_only):
                    # Make sure that we're not resending emails if we don't need to
                    send_email = True
        except:
            #If it runs on a day where a movie is out then just send the email as is so we can fill up the text file later on
            send_email = True

    with open(unseen_text_file, 'w') as unseen_page_data:
        # Keep track of the current state of the web page so we don't resend emails
        unseen_page_data.write(page_data_only)
    return send_email

if __name__ == '__main__':
    logging.info("Running Odeon emailer")
    scraper = cloudscraper.create_scraper()
    if(scrapeData('scream_unseen', scraper) == True):
        logging.info("Sending Scream Unseen Email")
        sendEmail('scream_unseen')

    if(scrapeData('screen_unseen', scraper) == True):
        logging.info("Sending Screen Unseen Email")
        sendEmail('screen_unseen')
