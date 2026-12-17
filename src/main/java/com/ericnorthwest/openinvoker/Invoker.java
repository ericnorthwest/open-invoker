package com.ericnorthwest.openinvoker;

import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectCategory;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.EntityType.Builder;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.attributes.AttributeModifier.Operation;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.Item.Properties;
import net.minecraft.world.level.Level;
import net.minecraftforge.event.BuildCreativeModeTabContentsEvent;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.fml.ModLoadingContext;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.config.ModConfig.Type;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

@Mod("openinvoker")
public final class Invoker {
   public static final String ID = "openinvoker";
   public static final DeferredRegister<Item> ITEMS = DeferredRegister.create(ForgeRegistries.ITEMS, "openinvoker");
   public static final RegistryObject<Item> SCYTHE = ITEMS.register("scythe_of_vyse", () -> new InvokerItems(false));
   public static final RegistryObject<Item> REFRESHER = ITEMS.register("refresher_orb", () -> new InvokerItems(true));
   public static final DeferredRegister<MobEffect> EFFECTS = DeferredRegister.create(ForgeRegistries.MOB_EFFECTS, "openinvoker");
   public static final RegistryObject<MobEffect> HEX = EFFECTS.register(
      "hex",
      () -> (new MobEffect(MobEffectCategory.HARMFUL, 11656289) {})
         .addAttributeModifier(Attributes.MOVEMENT_SPEED, "a2feabc8-2afd-4eed-a9a7-d977533b9a20", -0.8, Operation.MULTIPLY_TOTAL)
   );
   public static final RegistryObject<Item> ESSENCE = ITEMS.register("essence", () -> new Item(new Properties().stacksTo(1).rarity(Rarity.EPIC)) {
      public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
         if (player instanceof ServerPlayer p) {
            InvokerLogic.toggle(p);
         }

         return InteractionResultHolder.sidedSuccess(player.getItemInHand(hand), level.isClientSide);
      }
   });
   public static final DeferredRegister<EntityType<?>> ENTITIES = DeferredRegister.create(ForgeRegistries.ENTITY_TYPES, "openinvoker");
   public static final RegistryObject<EntityType<ArcaneVisual>> VISUAL = ENTITIES.register(
      "arcane_visual",
      () -> Builder.of(ArcaneVisual::new, MobCategory.MISC).sized(0.1F, 0.1F).clientTrackingRange(8).updateInterval(1).build("openinvoker:arcane_visual")
   );

   public static ResourceLocation id(String path) {
      return new ResourceLocation("openinvoker", path);
   }

   public Invoker() {
      IEventBus bus = FMLJavaModLoadingContext.get().getModEventBus();
      ITEMS.register(bus);
      EFFECTS.register(bus);
      InvokerSounds.REGISTER.register(bus);
      ENTITIES.register(bus);
      bus.addListener(this::creative);
      InvokerNetwork.register();
      ModLoadingContext.get().registerConfig(Type.COMMON, InvokerConfig.SPEC);
   }

   private void creative(BuildCreativeModeTabContentsEvent e) {
      if (e.getTabKey() == CreativeModeTabs.TOOLS_AND_UTILITIES) {
         e.accept(ESSENCE);
         e.accept(SCYTHE);
         e.accept(REFRESHER);
      }
   }
}
