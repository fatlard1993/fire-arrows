package justfatlard.fire_arrows;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import net.fabricmc.loader.api.FabricLoader;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.io.IOException;
import java.io.Reader;
import java.nio.file.AtomicMoveNotSupportedException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;

/** {@code config/fire-arrows.json}, written with its defaults on first run. */
public final class FireArrowsConfig {
	private static final Logger LOGGER = LoggerFactory.getLogger(Main.MOD_ID);
	private static final Gson GSON = new GsonBuilder().setPrettyPrinting().create();
	private static final Path PATH = FabricLoader.getInstance().getConfigDir().resolve("fire-arrows.json");

	/** Off, an explosive arrow still hurts what it hits and leaves the ground as it was. */
	public boolean explosiveBreaksBlocks = true;

	/**
	 * The file is there and could not be read. The mod then runs on its defaults, and nothing is
	 * written over the file until a setting is changed on purpose. Never saved: transient.
	 */
	private transient boolean unreadable;

	public static FireArrowsConfig load() {
		FireArrowsConfig config = new FireArrowsConfig();
		// "Not known to be missing" rather than "known to be there": reading it is what finds out
		// whether a file the game may not look at can be read.
		if (!Files.notExists(PATH)) {
			try (Reader reader = Files.newBufferedReader(PATH)) {
				FireArrowsConfig read = GSON.fromJson(reader, FireArrowsConfig.class);
				// An empty file reads as null: emptied by hand, and what it held is not known.
				if (read == null) throw new IOException("it is empty");
				config = read;
			} catch (IOException | RuntimeException e) {
				return unreadable(e);
			}
		}
		config.save();
		return config;
	}

	public void setExplosiveBreaksBlocks(boolean on) {
		explosiveBreaksBlocks = on;
		save();
	}

	/**
	 * A file that will not read. Saving the defaults over it lost every setting in it to one typo;
	 * now it is copied aside to {@code .bad}, left where it is, and the defaults are kept in memory.
	 */
	private static FireArrowsConfig unreadable(Exception why) {
		Path aside = PATH.resolveSibling(PATH.getFileName() + ".bad");
		try {
			Files.copy(PATH, aside, StandardCopyOption.REPLACE_EXISTING);
		} catch (IOException | RuntimeException e) {
			LOGGER.error("[fire-arrows] Could not copy {} aside to {}: {}", PATH, aside, e.toString());
		}
		LOGGER.error("[fire-arrows] {} could not be read ({}). Running on the defaults; nothing will be written over"
			+ " the file until a setting is changed in the mod menu. Fix it and restart to have it back; a copy is at {}",
			PATH, why.toString(), aside);
		FireArrowsConfig defaults = new FireArrowsConfig();
		defaults.unreadable = true;
		return defaults;
	}

	private void save() {
		if (unreadable) {
			// Only ever reached from a setting changed on purpose: load never saves an unreadable file.
			unreadable = false;
			LOGGER.warn("[fire-arrows] {} is being written over by a setting changed on purpose; what it held is in {}.bad", PATH, PATH.getFileName());
		}
		try {
			Files.createDirectories(PATH.getParent());
			// Written beside the real file and moved over it whole: opening the real file to write
			// empties it first, and a game stopped mid-write leaves a torn file read back as defaults.
			Path tmp = PATH.resolveSibling(PATH.getFileName() + ".tmp");
			Files.writeString(tmp, GSON.toJson(this));
			try {
				Files.move(tmp, PATH, StandardCopyOption.REPLACE_EXISTING, StandardCopyOption.ATOMIC_MOVE);
			} catch (AtomicMoveNotSupportedException e) {
				Files.move(tmp, PATH, StandardCopyOption.REPLACE_EXISTING);
			}
		} catch (IOException e) {
			LOGGER.error("Failed to write {}", PATH, e);
		}
	}
}
