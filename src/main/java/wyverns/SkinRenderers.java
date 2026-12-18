package wyverns;

import com.github.alexthe666.iceandfire.client.IafClientSetup;
import com.github.alexthe666.iceandfire.client.render.entity.RenderDragonBase;
import com.github.alexthe666.iceandfire.client.render.entity.RenderLightningDragon;
import com.github.alexthe666.iceandfire.client.render.entity.layer.LayerDragonEyes;
import com.github.alexthe666.iceandfire.client.render.entity.layer.LayerDragonArmor;
import com.github.alexthe666.iceandfire.entity.EntityDragonBase;
import com.github.alexthe666.iceandfire.entity.IafEntityRegistry;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.EntityRenderersEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.event.lifecycle.InterModEnqueueEvent;
import org.apache.logging.log4j.LogManager;
import org.apache.logging.log4j.Logger;

import java.io.IOException;

/** Register on the client queue after Ice and Fire has registered its own three renderers.
 * The original subclasses still handle size, pitch, riders, banners and lightning. */
@Mod.EventBusSubscriber(modid = TriuneWyverns.ID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class SkinRenderers {
    static final SkinModel[] SKINS = new SkinModel[3];
    static final Logger LOG = LogManager.getLogger("TriuneWyverns");

    @SubscribeEvent
    public static void setup(InterModEnqueueEvent event) {
        event.enqueueWork(() -> {
            // Use the next lifecycle phase. Ice and Fire enqueues its own providers inside clientInit.
            // Its public helper delegates to EntityRenderers.register without a transformer.
            var registrations = new EntityRenderersEvent.RegisterRenderers();
            registrations.<EntityDragonBase>registerEntityRenderer(IafEntityRegistry.FIRE_DRAGON.get(), c -> create(c, 0));
            registrations.<EntityDragonBase>registerEntityRenderer(IafEntityRegistry.ICE_DRAGON.get(), c -> create(c, 1));
            registrations.<EntityDragonBase>registerEntityRenderer(IafEntityRegistry.LIGHTNING_DRAGON.get(), c -> create(c, 2));
            registrations.registerEntityRenderer(IafEntityRegistry.DRAGON_SKULL.get(), TrophyRenderer::new);
            LOG.info("Registered the three client skins and the matching skulls");
        });
    }

    @SuppressWarnings("unchecked")
    private static RenderDragonBase create(EntityRendererProvider.Context context, int type) {
        try {
            SkinModel skin = new SkinModel(type);
            SKINS[type] = skin;
            LOG.info("Bound {} skin to {} animated joints", skin.element, skin.mesh.jointCount());
            return type == 2 ? new Storm(context, skin) : new Element(context, skin, type);
        } catch (IOException | RuntimeException ex) {
            SKINS[type] = null;
            LOG.error("Could not bind dragon skin {}. Retaining the Ice and Fire renderer.", type, ex);
            return switch (type) {
                case 2 -> new RenderLightningDragon(context, IafClientSetup.LIGHTNING_DRAGON_BASE_MODEL, 2);
                case 1 -> new RenderDragonBase(context, IafClientSetup.ICE_DRAGON_BASE_MODEL, 1);
                default -> new RenderDragonBase(context, IafClientSetup.FIRE_DRAGON_BASE_MODEL, 0);
            };
        }
    }

    // The new atlas includes the eyelids, light-emitting eyes and equipped armor in the main batch.
    // Keeping the two old UV overlays as well would paint the original eyes over the new cheek.
    private static boolean integrated(Object layer) {
        return layer instanceof LayerDragonArmor || layer instanceof LayerDragonEyes;
    }

    private static final class Element extends RenderDragonBase {
        private final SkinModel skin;
        @SuppressWarnings("unchecked")
        Element(EntityRendererProvider.Context context, SkinModel model, int type) {
            super(context, model, type);
            this.skin = model;
            f_115291_.removeIf(SkinRenderers::integrated);
        }
        @Override public ResourceLocation getTextureLocation(EntityDragonBase dragon) {
            return skin.texture(dragon.getVariant());
        }
    }

    private static final class Storm extends RenderLightningDragon {
        private final SkinModel skin;
        Storm(EntityRendererProvider.Context context, SkinModel model) {
            super(context, model, 2);
            this.skin = model;
            f_115291_.removeIf(SkinRenderers::integrated);
        }
        @Override public ResourceLocation getTextureLocation(EntityDragonBase dragon) {
            return skin.texture(dragon.getVariant());
        }
    }
}
