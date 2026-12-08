import requests

url = "https://itunes.apple.com/lookup?upc="


def albumLookup(bcode):
	try:
		# Making our url
		urlConst = url + bcode

		# Basic fetch
		res = requests.get(urlConst, timeout=10)
		data = res.json()

		# Formatting and grabbing data
		if data['resultCount'] == 0:
			return None

		# Displaying the data to the user
		album_info = data['results'][0]
		print(f"[>] al_in: {album_info}")
		return {
			"title": album_info.get('collectionName'),
			"artist": album_info.get('artistName'),
			"coverUrl": album_info.get("artworkUrl100"),
			"trackCount": album_info.get("trackCount"),
			"releaseDate": album_info.get("releaseDate"),
			"playedLast": album_info.get("playedLast"),
			"playCount": album_info.get("playCount"),
			"ean13": bcode
		}
	# Handle basic fetch errs
	except requests.exceptions.RequestException as e:
		print(f"[!] Fetch Err: {e}")

	# Handle malformed data
	except (KeyError, IndexError) as e:
		print(f"[!] Unexpected res Ouput: {e}")
