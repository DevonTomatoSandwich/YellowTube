def get_url(url):
    return url


def type(url):
    if not "www.youtube.com/" in url:
        return "not youtube"

    if "/watch?v=" in url:
        if "&list=" in url:
            return "single_and_playlist"
        else:
            return "single"
    elif "/playlist?list=" in url:
        return "playlist"
    else:
        "no track or playlist detected"


# def reform_url_as_track(url):
#   return url.split("&list")[0]

# def reform_url_as_playlist(url):
#   prefix = "https://www.youtube.com/playlist?list="
#   playlist_data = url.split("&list")[1].split("&")[0]
#   return prefix + playlist_data
